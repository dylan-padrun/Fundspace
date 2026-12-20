"""Safe API error messages. Do not echo exceptions containing private data."""

ACTION_MESSAGES = {
    'catalogs': 'Die gespeicherten Gemeinden und Rechtsformen konnten nicht geladen werden.',
    'settings': 'Die Einstellungen konnten nicht gelesen oder gespeichert werden. Lade die Seite erneut.',
    'load_profiles': 'Die Vereinsprofile konnten nicht geladen werden. Lade die Seite erneut.',
    'researches': 'Die Recherchen konnten nicht geladen werden. Lade die Seite erneut.',
    'research': 'Die Recherche konnte nicht gelesen werden. Öffne sie erneut aus der Übersicht.',
    'start_research': 'Die Recherche konnte nicht gestartet werden. Prüfe die Angaben und versuche es erneut.',
    'archive': 'Die Recherche konnte nicht archiviert oder wiederhergestellt werden. Lade die Übersicht neu und versuche es erneut.',
    'resume': 'Der Abruf konnte nicht fortgesetzt werden. Öffne die Recherche erneut und prüfe den aktuellen Stand.',
    'results': 'Die Ergebnisse konnten nicht geladen werden. Öffne die Recherche erneut.',
    'assessment_summary': 'Die Bewertungsübersicht konnte nicht geladen werden. Öffne die Recherche erneut.',
    'assessment_preview': 'Die Bewertung konnte nicht vorbereitet werden. Wähle die Recherche und das Vereinsprofil erneut.',
    'organization': 'Die Organisation konnte nicht gespeichert werden. Prüfe den Namen und die Quelle und versuche es erneut.',
}
def explain(error, action):
    from fundspace.services import request_control
    from fundspace.platform_support import CredentialError
    if isinstance(error,CredentialError): return str(error)
    if isinstance(error,request_control.Cooldown):
        return 'Registeranbieter: Eine gespeicherte Wartezeit ist noch aktiv. Bitte versuche es danach manuell erneut.'
    if isinstance(error,request_control.Busy):
        return 'Eine andere Registeranfrage läuft. Bitte versuche es später manuell erneut.'
    code=getattr(getattr(error,'response',None),'status_code',None)
    if action=='profile':
        from fundspace.storage.sqlite_store import ProfileVersionConflict, ProfileUpdateConflict
        if isinstance(error, ProfileUpdateConflict):
            return str(error)
        if isinstance(error, ProfileVersionConflict):
            return 'Diese Profilversion besitzt bereits einen anderen Text. Das bisherige Profil bleibt unverändert.'
        return 'Das Vereinsprofil konnte nicht gespeichert werden. Prüfe, ob ein Name und ein lesbares PDF vorhanden sind.'
    if action=='assessment':
        return 'Die KI-Bewertung konnte nicht gestartet werden. Prüfe den gewählten KI-Anbieter in den Einstellungen. Gespeicherte Bewertungen bleiben erhalten.'
    if action=='export':
        return 'Excel konnte nicht erstellt werden. Deine gespeicherten Ergebnisse bleiben erhalten. Versuche es erneut.'
    if action in ACTION_MESSAGES:
        return ACTION_MESSAGES[action]
    if code in (429,503):
        return 'Der Datenanbieter ist momentan ausgelastet. Bitte versuche es später erneut. Gespeicherte Ergebnisse bleiben erhalten.'
    if action == 'zefix' and code in (401,403):
        return 'Zefix hat den Zugang abgelehnt. Prüfe Benutzername und Passwort unter Einstellungen.'
    if action=='count':
        return 'Die Trefferzahl konnte nicht ermittelt werden. Prüfe die Internetverbindung und versuche es erneut. Es wurden keine Organisationsdetails heruntergeladen.'
    return 'Die Verbindung konnte nicht hergestellt werden. Prüfe deinen Zefix-Zugang und die Internetverbindung unter Einstellungen. Gespeicherte Ergebnisse bleiben erhalten.'
