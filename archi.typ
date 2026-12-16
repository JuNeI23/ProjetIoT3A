// ============================================================================
// Configuration générale du document
// ============================================================================

#set document(
  title: "Architecture IoT — Entrepôt connecté",
)

#set page(
  paper: "a4",
  margin: (x: 2.2cm, y: 2.2cm),
  numbering: "1 / 1",
  footer: context align(right, text(size: 8.5pt, fill: rgb("#64748b"))[
    Projet IoT 3A — Architecture #h(1em) | #h(1em) #counter(page).display("1 / 1", both: true)
  ]),
)

#set text(
  font: ("Inter", "Liberation Sans", "DejaVu Sans"),
  size: 10.5pt,
  lang: "fr",
  fill: rgb("#1e293b"),
)

#set par(
  justify: true,
  leading: 0.65em,
)

#set heading(numbering: "1.1")

// ============================================================================
// Styles des titres
// ============================================================================

#show heading.where(level: 1): it => block(
  width: 100%,
  above: 1.6em,
  below: 0.9em,
  inset: (bottom: 5pt),
  stroke: (bottom: 0.8pt + rgb("#cbd5e1")),
  text(size: 14pt, weight: "bold", fill: rgb("#1e3a8a"), it),
)

#show heading.where(level: 2): it => block(
  above: 1.3em,
  below: 0.7em,
  text(size: 12pt, weight: "bold", fill: rgb("#0369a1"), it),
)

#show heading.where(level: 3): it => block(
  above: 1em,
  below: 0.5em,
  text(size: 10.5pt, weight: "bold", fill: rgb("#334155"), it),
)

// ============================================================================
// Styles des listes & du code (blocs + code en ligne)
// ============================================================================

#set list(
  marker: text(fill: rgb("#2563eb"))[•],
  indent: 0.8em,
  body-indent: 0.6em,
)

#show raw.where(block: false): box.with(
  fill: rgb("#f1f5f9"),
  inset: (x: 3.5pt, y: 0pt),
  outset: (y: 2.5pt),
  radius: 3pt,
)

#show raw.where(block: true): it => block(
  width: 100%,
  fill: rgb("#f8fafc"),
  stroke: 0.8pt + rgb("#cbd5e1"),
  radius: 5pt,
  clip: true,
  breakable: false,
  above: 0.7em,
  below: 1em,
  [
    #if it.lang != none {
      block(
        width: 100%,
        fill: rgb("#e2e8f0"),
        stroke: (bottom: 0.7pt + rgb("#cbd5e1")),
        inset: (x: 11pt, y: 4.5pt),
        below: 0pt,
        text(size: 8pt, weight: "bold", fill: rgb("#475569"))[
          Code #upper(it.lang)
        ],
      )
    }
    #block(
      width: 100%,
      above: 0pt,
      inset: (x: 12pt, y: 10pt),
      text(
        font: ("JetBrains Mono", "Fira Code", "DejaVu Sans Mono"),
        size: 9.2pt,
        it,
      ),
    )
  ],
)

// Composant d'encadré informatif
#let callout(title, body, accent: rgb("#2563eb"), bg: rgb("#eff6ff")) = block(
  width: 100%,
  fill: bg,
  stroke: (left: 3pt + accent, rest: 0.6pt + rgb("#dbeafe")),
  radius: 4pt,
  inset: (x: 12pt, y: 9pt),
  above: 0.8em,
  below: 1em,
  [
    #text(weight: "bold", fill: accent, size: 9.5pt, title)
    #v(0.25em)
    #body
  ],
)

// ============================================================================
// En-tête du document
// ============================================================================

#block(
  width: 100%,
  fill: rgb("#f8fafc"),
  stroke: (left: 4pt + rgb("#1e3a8a"), rest: 0.7pt + rgb("#e2e8f0")),
  radius: 5pt,
  inset: (x: 16pt, y: 14pt),
  below: 1.2em,
  [
    #text(size: 8.5pt, weight: "bold", fill: rgb("#2563eb"))[
      PROJET IOT 3A — ENTREPÔT CONNECTÉ
    ]
    #v(0.2em)
    #text(size: 18pt, weight: "bold", fill: rgb("#0f172a"))[
      Architecture logicielle & réseau
    ]
    #v(0.35em)
    #text(size: 9.5pt, fill: rgb("#475569"))[
      4 ESP #h(0.6em) · #h(0.6em) Stack `CoAP / UDP / IPv4` #h(0.6em) · #h(0.6em) Arduino (C/C++)
    ]
  ],
)

// ============================================================================
// Contenu
// ============================================================================

= Introduction

Ce document présente une idée d'architecture pour le projet. Il sert de référence pour structurer la réalisation du code.

= Découpage du besoin

L'architecture repose sur *4 ESP* qui communiquent entre eux : l'un sert de serveur central, tandis que les autres servent principalement de modules IoT envoyant leurs données à celui désigné comme serveur.

#callout(
  "Convention de nommage",
  [
    - *Serveur* : désigne l'ESP jouant le rôle de serveur central.
    - *ESP* : désigne les autres cartes chargées de collecter et d'envoyer les données.
  ],
)

== Côté serveur

Pour le serveur, le besoin est de recevoir les différents signaux sans souci : en passant par le Wi-Fi, on évite les collisions et on peut récupérer les communications sans problème. Le serveur doit donc simplement rester en *écoute permanente* sur *3 canaux* différents :

- *Température* : pour remonter la température des frigos ;
- *Contenu du frigo* : pour remonter quels objets sont disponibles dans le frigo ;
- *Batterie* : pour savoir si la batterie d'un frigo est bientôt vide.

== Côté client (ESP)

Du côté client, il faudra implanter une architecture permettant de récupérer ces trois données depuis les capteurs, puis de les envoyer au serveur.

Pour ce faire, il faudra déterminer comment bien récupérer les données, puis les envoyer sur le bon canal comme indiqué précédemment.

== Stack réseau

Pour la stack, on utilise l'empilement protocolaire suivant :

#align(center, block(
  fill: rgb("#f1f5f9"),
  stroke: 0.8pt + rgb("#cbd5e1"),
  radius: 4pt,
  inset: (x: 16pt, y: 8pt),
  text(weight: "bold", fill: rgb("#0f172a"))[`CoAP` / `UDP` / `IPv4`],
))

= Idée de code

Puisque l'on code en C/C++ sur Arduino, le programme s'articule en deux phases :

- *Une phase d'initialisation* : permet de mettre la connexion en place.
- *Une phase de boucle* : permet l'envoi continu des données une fois la connexion établie.

== Initialisation

=== Code serveur

On doit dans un premier temps définir quelques fonctions sous jaceante et quelques variables :

On commence par configurer la connexion au réseau Wi-Fi :

```C
const char* ssid = "<nom du wifi>"
const char* mdp = "<MDP Wifi>"
IPAdresse monAdresse;
```

On poursuit la connexion avec UDP par-dessus cette couche IPv4 :

```C
WiFiUDP Udp;
Coap coap(Udp);
int localUdpPort = 4832;
```

Il nous faut ensuite l'un des éléments les plus importants, le _callback_ qui va nous servir à savoir quoi faire des messages qui nous arrive, il faudra en définir une par channel et donc 3 en tout :

```C
void callbackTemp(CoapPacket &packet, IPAddress ip, int port){...}

void callbackCont(CoapPacket &packet, IPAddress ip, int port){...}

void callbackBatterie(CoapPacket &packet, IPAddress ip, int port){...}
```




Ensuite on peut passer dans la grosse phase d'initialisation :

```C
void setup(){
   Serial.begin(115200);
}
```
Ce qui est fait ensuite est réalisé dans le setup (jusqu'à la mention explicite de la sortie du setup).

On doit connecter le module au wifi :

```C
  // On explique qu'on se connecte
  Serial.printf("Connection a %s", ssid);
  WiFi.begin(ssid, mdp);

  // Tant qu'on à a pas le wifi en mode "connecté"
  while (WiFi.status() != WL_CONNECTED)
  {
    delay(500);
    Serial.print(".");
  }
  Serial.println(" connecte");

  // Une fois connecté on peut donner son adresse IP
  monAdresseIp = WiFi.localIP();
  Serial.printf("Mon adresse IP est ");
  Serial.println(monAdresseIp);
```

Une fois le wifi connecté on peut mettre en place UDP et COAP :

```C
Udp.begin(localUdpPort);

coap.server(callbackTemp, "temp");
coap.server(callbackCont, "cont");
coap.server(callbackBatterie, "Batterie");
```

Cette architecture serveur doit normalement permettre de récupérer les données des différents ESP sur les bons channels et d'activé les bonnes fonctions par la suite.
