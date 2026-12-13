"""Official identifiers from the published RDF example and PublicREST OpenAPI."""
import re
import requests
from fundspace.storage import core
from fundspace.services import request_control
BASE='https://www.zefix.admin.ch/ZefixPublicREST/api/v1'
SPARQL='https://register.ld.admin.ch/query'
COMPANY='https://register.ld.admin.ch/zefix/company/'
MUNICIPALITY='https://ld.admin.ch/municipality/'
LEGAL_FORM='https://ld.admin.ch/ech/97/legalforms/'
PREFIX='PREFIX schema: <http://schema.org/> PREFIX admin: <https://schema.ld.admin.ch/> '
GRAPH='https://lindas.admin.ch/foj/zefix'

class IdentityError(ValueError): pass
class DataError(ValueError): pass
class ProtocolError(ValueError):
    """A failed exchange cannot be attributed to an individual organisation."""


def zefix(path,auth):
    r=request_control.send(lambda: requests.get(BASE+path,auth=auth,timeout=30,allow_redirects=False), timeout=30)
    if 300 <= r.status_code < 400: raise ProtocolError('Unerwartete Weiterleitung.')
    r.raise_for_status(); return r.json()


def form_code(value):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9]{4}',value): raise DataError('Ungültige amtliche Rechtsformkennung.')
    return value


def town_code(value):
    if not re.fullmatch(r'[0-9]{1,5}',str(value)) or int(value)<=0: raise DataError('Ungültige Gemeindenummer.')
    return str(int(value))


def catalogs(auth):
    towns,forms=zefix('/community',auth),zefix('/legalForm',auth)
    if not isinstance(towns,list) or not towns or not isinstance(forms,list) or not forms: raise DataError('Ungültige Auswahllisten.')
    ids=[town_code(t['bfsId']) for t in towns]; codes=[form_code(f['uid']) for f in forms]
    if len(set(ids))!=len(ids) or len(set(codes))!=len(codes) or any(not t.get('name') or not t.get('canton') for t in towns): raise DataError('Ungültige Auswahllisten.')
    return towns,forms


def detail(ehra,auth):
    """Single REST lookup only. Never called by regional importer."""
    if not re.fullmatch(r'[0-9]+',str(ehra)): raise IdentityError('Ungültige Registerkennung.')
    return zefix('/company/ehraid/'+str(int(ehra)),auth)


def pattern(towns,forms=None):
    ids=' '.join(f'<{MUNICIPALITY}{town_code(t["bfsId"])}>' for t in towns)
    if not ids: raise DataError('Keine Gemeinden ausgewählt.')
    body=f'VALUES ?municipality {{ {ids} }} ?company a admin:ZefixOrganisation ; admin:municipality ?municipality .'
    if forms is not None:
        values=' '.join(f'<{LEGAL_FORM}{form_code(f["uid"])}>' for f in forms)
        if not values: raise DataError('Keine Rechtsformen ausgewählt.')
        body+=f' ?company schema:additionalType ?type . VALUES ?type {{ {values} }}'
    return f'GRAPH <{GRAPH}> {{ {body} }}'


def query(q):
    r=request_control.send(lambda: requests.post(SPARQL,data={'query':PREFIX+q},headers={'Accept':'application/sparql-results+json'},timeout=60,allow_redirects=False), timeout=60)
    if 300 <= r.status_code < 400: raise ProtocolError('Unerwartete Weiterleitung.')
    r.raise_for_status(); rows=r.json()['results']['bindings']
    if not isinstance(rows,list): raise ValueError('Ungültige Registerantwort.')
    return rows


def count(towns,forms=None):
    rows=query('SELECT (COUNT(DISTINCT ?company) AS ?total) WHERE { '+pattern(towns,forms)+' }')
    n=int(rows[0]['total']['value'])
    if n<0: raise DataError('Ungültige Trefferzahl.')
    return n


def valid_uri(uri):
    return isinstance(uri,str) and bool(re.fullmatch(re.escape(COMPANY)+r'[0-9]+',uri))


def candidates(town,after='',limit=200,forms=None):
    if after and not valid_uri(after): raise IdentityError('Ungültiger Fortschrittsmarker.')
    if not 1<=int(limit)<=200: raise DataError('Ungültige Seitengrösse.')
    q='SELECT DISTINCT ?company WHERE { '+pattern([town],forms)+f' FILTER(STR(?company) > "{after or ""}") }} ORDER BY STR(?company) LIMIT {int(limit)}'
    uris=[x['company']['value'] for x in query(q)]
    if len(uris)>limit or any(not valid_uri(u) or u<=(after or '') for u in uris): raise IdentityError('Ungültige Registerkennung oder Seitennavigation.')
    return sorted(set(uris))


def public_detail(uri):
    if not valid_uri(uri): raise IdentityError('Ungültige Registerkennung.')
    # Legal name, description and identifier predicates evidenced by the official RDF example.
    q=f'''SELECT DISTINCT ?company ?municipality ?type ?legalName ?name ?purpose ?uid WHERE {{
      GRAPH <{GRAPH}> {{ VALUES ?company {{ <{uri}> }}
      ?company a admin:ZefixOrganisation ; admin:municipality ?municipality ; schema:additionalType ?type .
      OPTIONAL {{ ?company schema:legalName ?legalName }}
      OPTIONAL {{ ?company schema:name ?name }}
      OPTIONAL {{ ?company schema:description ?purpose }}
      OPTIONAL {{ ?company schema:identifier ?id . ?id schema:name "CompanyUID" ; schema:value ?uid }}
      }} }} LIMIT 101'''
    rows=query(q)
    if not rows: return None
    if len(rows)>100: raise DataError('Mehrdeutige Registerantwort.')
    def unique(key):
        vals={r[key]['value'] for r in rows if key in r}
        if len(vals)>1: raise IdentityError('Widersprüchliche Registerzuordnung.')
        return next(iter(vals),'')
    def text(key):
        values=[r[key] for r in rows if key in r and r[key].get('value')]
        values.sort(key=lambda x:(x.get('xml:lang','') not in ('de',''),x.get('xml:lang','')!='de',x['value']))
        return values[0]['value'] if values else ''
    if unique('company')!=uri: raise IdentityError('Registerkennung stimmt nicht überein.')
    muni=unique('municipality'); form=unique('type')
    if not muni.startswith(MUNICIPALITY) or not form.startswith(LEGAL_FORM): raise IdentityError('Unbekannte amtliche Kennung.')
    return {'ehraid':uri.rsplit('/',1)[-1],'legalSeatId':int(town_code(muni[len(MUNICIPALITY):])),
            'legalForm':{'uid':form_code(form[len(LEGAL_FORM):])},'name':text('legalName') or text('name'),
            'purpose':text('purpose'),'uid':unique('uid'),'status':'ACTIVE','source':'LINDAS','uri':uri}


def normalize(raw,town,uri,forms, *, catalog=None):
    if raw is None: return None
    if not isinstance(raw,dict) or not valid_uri(uri) or str(raw.get('ehraid'))!=uri.rsplit('/',1)[-1]: raise IdentityError('Registerkennung stimmt nicht überein.')
    if town_code(raw.get('legalSeatId'))!=town_code(town['bfsId']): return None
    if raw.get('status')!='ACTIVE': return None
    code=form_code((raw.get('legalForm') or {}).get('uid'))
    if forms is not None and code not in forms: return None
    if not isinstance(raw.get('name'),str) or not raw['name'].strip(): raise DataError('Organisationsname fehlt.')
    labels=(raw['legalForm'].get('name') or {})
    if catalog is None and isinstance(forms, dict):
        catalog = forms
    if catalog:
        labels = catalog.get(code, {}).get('name') or labels
    purpose=raw.get('purpose') or ''
    if not isinstance(purpose,str): raise DataError('Ungültiger Organisationszweck.')
    return {'name':raw['name'],'form':labels.get('de') or code,'town':town['name'] if town['name'].endswith(' ('+town['canton']+')') else town['name']+' ('+town['canton']+')','purpose':purpose,'source':'LINDAS (offene Zefix-Kerndaten)' if raw.get('source')=='LINDAS' else 'Zefix PublicREST','raw':raw,'date':core.now()}
