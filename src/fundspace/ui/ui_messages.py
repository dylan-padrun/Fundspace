"""Safe, actionable messages. Do not echo exceptions containing private data."""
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
        return 'Die KI-Bewertung wurde unterbrochen. Bisher gespeicherte Bewertungen bleiben erhalten. Prüfe, ob das lokale KI-Programm Ollama läuft und das ausgewählte Modell verfügbar ist. Versuche es anschliessend erneut.'
    if action=='export':
        return 'Excel konnte nicht erstellt werden. Deine gespeicherten Ergebnisse bleiben erhalten. Versuche es erneut.'
    if code in (429,503):
        return 'Der Datenanbieter ist momentan ausgelastet. Bitte versuche es später erneut. Gespeicherte Ergebnisse bleiben erhalten.'
    if code in (401,403):
        return 'Zefix hat den Zugang abgelehnt. Prüfe Benutzername und Passwort unter Einstellungen.'
    if action=='count':
        return 'Die Trefferzahl konnte nicht ermittelt werden. Prüfe die Internetverbindung und versuche es erneut. Es wurden keine Organisationsdetails heruntergeladen.'
    return 'Die Verbindung konnte nicht hergestellt werden. Prüfe deinen Zefix-Zugang und die Internetverbindung unter Einstellungen. Gespeicherte Ergebnisse bleiben erhalten.'
