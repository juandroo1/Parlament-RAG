# Deployment der öffentlichen Demo

Die öffentliche Demo läuft unter <https://frag-das-parlament.duckdns.org>. Sie läuft mit denselben Compose-Dateien wie lokal, ergänzt um [`docker-compose.prod.yml`](../docker-compose.prod.yml):

- **Caddy** ist der einzige öffentliche Service (Port 80 und 443) und holt das HTTPS-Zertifikat automatisch bei Let's Encrypt. `db`, `app` und `web` sind nur im internen Netz erreichbar.
- **Antworten mit Claude Haiku 5.5** über einen API-Key, nie über ein Claude-Abo (AK-6.3).
- **Kostendeckel:** 5 USD pro Kalendermonat. Jeden Tag steht der Rest geteilt durch die verbleibenden Tage zur Verfügung, am Monatsanfang also rund 0,17 USD oder etwa 100 Fragen. Ist das Tagesbudget aufgebraucht, antwortet die Demo bis Mitternacht (UTC) mit einem Hinweis.
- **Rate-Limit:** 10 Fragen pro Stunde und Besucherin bzw. Besucher.
- **Datenschutz:** Die Fragen werden nicht geloggt. IP-Adressen bleiben nur für das Rate-Limit im Arbeitsspeicher, Caddy schreibt keine Zugriffslogs.

Die Werte stehen fest in `docker-compose.prod.yml`, damit eine aus `.env.example` kopierte `0` sie nicht ausschalten kann. Ändern heisst: die Datei ändern, committen, auf dem Server neu starten.

## 1. Was es braucht

| Was | Empfehlung | Kosten |
|---|---|---|
| Server | Linux-VM mit 4 vCPU und 8 GB RAM, Ubuntu 24.04 LTS (UEFI, eine Partition über den ganzen Speicher). Die Demo läuft bei netcup; ebenso geeignet sind Hetzner Cloud (CX33) oder Infomaniak VPS Lite (Standort Schweiz). Weniger als 8 GB RAM reicht nicht: Das Embedding-Modell allein braucht rund 2,5 GB | rund 9 € (netcup, Hetzner) bis CHF 18 (Infomaniak) pro Monat |
| API-Key | In der [Claude Console](https://platform.claude.com) einen eigenen Workspace für die Demo anlegen, dort ein **Ausgabenlimit** (z. B. 5 USD pro Monat) setzen und einen API-Key nur für die Demo erstellen | nach Verbrauch, höchstens das Limit |
| Domain | Eigene Domain oder Subdomain mit einem A-Record auf die IP des Servers. Kostenlos: eine Subdomain bei [DuckDNS](https://www.duckdns.org) (die Demo nutzt `frag-das-parlament.duckdns.org`) oder `<ip-mit-bindestrichen>.sslip.io`. Der Hostname im Panel des Anbieters ist meist kein eigener DNS-Eintrag | eigene Domain rund 10 bis 15 CHF pro Jahr, DuckDNS gratis |

Das Ausgabenlimit in der Console ist die zweite Sicherung: Es greift auch dann, wenn in der App etwas schiefgeht.

Der Server braucht rund 20 GB Speicher (Images rund 3 GB, Datenbank 4 GB, Embedding-Modell rund 4 GB, dazu Build-Cache); während eines Restores kommen Dump und Kopie im Container dazu (je rund 1,4 GB).

Die Console bietet für die Kosten zwei weitere Grenzen: Guthaben vorausbezahlen und das automatische Nachladen ausgeschaltet lassen, dazu das Ausgabenlimit im Workspace der Demo.

## 2. Server vorbereiten

Als `root` auf dem Server. Ubuntu minimal bringt wenig mit, deshalb zuerst die Werkzeuge; `unattended-upgrades` spielt Sicherheitsupdates automatisch ein:

```bash
apt update && apt upgrade -y
apt install -y curl git ufw nano ca-certificates unattended-upgrades

adduser deploy && usermod -aG sudo deploy
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
install -m 600 -o deploy -g deploy /root/.ssh/authorized_keys /home/deploy/.ssh/authorized_keys
```

Wurde beim Bestellen kein SSH-Key hinterlegt, fehlt `/root/.ssh/authorized_keys`: dann den Public Key (`id_ed25519.pub`, erzeugt mit `ssh-keygen -t ed25519`) mit `nano` in `/home/deploy/.ssh/authorized_keys` einfügen und Besitz und Rechte wie oben setzen.

In einem **zweiten** Fenster `ssh deploy@<server-ip>` und `sudo whoami` testen (muss `root` ausgeben), erst dann weiter. Meldet `sudo` «not in the sudoers file», fehlt die Gruppe in den sudoers: `echo '%sudo ALL=(ALL:ALL) ALL' > /etc/sudoers.d/sudo-group && chmod 440 /etc/sudoers.d/sudo-group && visudo -c`, danach neu anmelden.

```bash
# Anmeldung nur mit SSH-Key; 00- gewinnt gegen Vorgaben des Anbieters (die erste Einstellung gilt)
printf 'PasswordAuthentication no\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/00-hardening.conf
sshd -t && systemctl restart ssh

ufw allow OpenSSH && ufw allow 80/tcp && ufw allow 443/tcp && ufw allow 443/udp && ufw enable
curl -fsSL https://get.docker.com | sh
usermod -aG docker deploy

# 4 GB Swap als Reserve gegen Speichermangel bei Lastspitzen
fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

Hat der Anbieter im Panel eine eigene Firewall, dort ebenfalls 22, 80 und 443 öffnen. Docker veröffentlicht nur die Ports von Caddy; die anderen Services haben in der Produktion keine Ports auf dem Host.

## 3. Code und Konfiguration

Als `deploy` auf dem Server:

```bash
git clone https://github.com/juandroo1/Parlament-RAG.git
cd Parlament-RAG
cp .env.example .env && chmod 600 .env
```

In `.env` anpassen:

```bash
POSTGRES_PASSWORD=<zufällig, z. B. openssl rand -hex 24>
ANTHROPIC_API_KEY=<Key aus dem Demo-Workspace>
DEMO_DOMAIN=<demo.example.ch>
# Alle docker-compose-Befehle nutzen damit automatisch die Produktion.
COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml
```

Modell, Budget und Rate-Limit setzt `docker-compose.prod.yml`; sie gehören nicht in die `.env`.

## 4. Daten übertragen

Statt auf dem Server rund 40 Stunden neu zu indexieren (so lange brauchte der Index lokal), kommt die fertige Datenbank als Dump (rund 1,4 GB) hinüber.

Lokal (Datenbank im Container läuft):

```bash
scripts/db_transfer.sh dump                      # schreibt data/parlrag.dump (rund 3 Minuten)
sha256sum data/parlrag.dump | cut -c1-16         # Prüfsumme notieren
scp data/parlrag.dump deploy@<server-ip>:Parlament-RAG/data/
```

Auf dem Server:

```bash
mkdir -p data
sha256sum data/parlrag.dump | cut -c1-16         # muss mit der Prüfsumme von oben übereinstimmen
docker compose up -d --wait db
scripts/db_transfer.sh restore                   # einige Minuten, zeigt am Schluss 97'407 Dokumente und 243'470 Chunks
rm data/parlrag.dump                             # nach der Prüfung der Demo
```

`restore` bricht ab, wenn die Datenbank schon Dokumente enthält; mit `FORCE=1` wird sie ersetzt. Bei einem Update der Daten (wie in Task 10.6 mit dem Korpus ab 2019) zuerst `docker compose stop app web caddy`, dann `FORCE=1 scripts/db_transfer.sh restore` und danach `docker compose up -d --build --wait --wait-timeout 300`; die Demo ist dabei rund 10 Minuten nicht erreichbar.

## 5. Starten und prüfen

```bash
docker compose up -d --build --wait --wait-timeout 300
docker compose ps                                # db, app, web und caddy "healthy"
docker compose exec app parlrag search "Test" --top 1   # prüft die Suche; lädt das Modell in den Cache
```

Danach unter `https://<DEMO_DOMAIN>` eine Frage stellen. Die API lädt das Embedding-Modell erst bei der ersten Frage, die sucht (rund 12 s); `parlrag search` mit `exec` läuft in einem eigenen Prozess und wärmt die API nicht vor. Auch der Vektor-Index (1,9 GB) muss nach einem Neustart erst in den Cache: Die ersten Suchen dauern bis rund 3 s, danach rund 0,7 s. Beim ersten Start lädt Caddy das Zertifikat; das dauert einige Sekunden. Die Domain muss dann schon auf den Server zeigen. Der erste Build dauert je nach Server 5 bis 15 Minuten.

Kontrolle im Betrieb:

```bash
docker compose logs app | grep ask_request       # pro Frage Status, Tokens, Kosten; ohne Wortlaut
docker compose exec db psql -U parlrag -d parlrag \
  -c "SELECT day, requests, round(cost_usd::numeric, 4) FROM api_usage ORDER BY day DESC LIMIT 7"
```

## 6. Aktualisieren und abschalten

```bash
git pull && docker compose up -d --build --wait  # neue Version; die Migrationen laufen beim Start
docker compose down                              # Demo abschalten, Daten bleiben in den Volumes
```

## Nutzungsbedingungen der Daten

Die [Nutzungsbedingungen der Parlamentsdienste](https://www.parlament.ch/de/%C3%BCber-das-parlament/fakten-und-zahlen/open-data-web-services) verlangen:

- die Quelle «Parlamentsdienste der Bundesversammlung, Bern»;
- keinen Eindruck einer amtlichen Veröffentlichung;
- keine inhaltlichen Änderungen an den Daten;
- das Datum des Downloads.

Die Web-UI nennt Quelle, Stand und Datum des Downloads im Footer und weist darauf hin, dass sie keine amtliche Veröffentlichung ist. Die Ausschnitte der Quellen erscheinen im Wortlaut mit Link auf das Original. Die Antworten sind als Erzeugnis eines KI-Modells gekennzeichnet.
