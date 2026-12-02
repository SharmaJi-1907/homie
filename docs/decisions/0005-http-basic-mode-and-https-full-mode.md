# 0005. Plain HTTP always works; HTTPS is optional and unlocks more

- **Status:** Replaced by 0006
- **Affects:** [ARCHITECTURE.md](../ARCHITECTURE.md) section 7, [UI rules](../../.claude/rules/ui.md)

## Context

Phones reach Homie at an address on the home network, such as `http://192.168.1.20:8000`. Browsers count only HTTPS and `localhost` as secure. On a plain home address they switch off the microphone, the live camera, service workers (so no offline use), installing to the home screen, barcode detection and notifications.

Homie needs the microphone for voice, which is its main difference from similar projects. But most households will not set up certificates before trying an app.

## Decision

Homie runs in two modes and always says which one it is in.

- **Basic mode, plain HTTP.** Works with no set-up. Everything except voice, live scanning and installing: photos come from the phone's camera through a file input, and labels are scanned by photographing them.
- **Full mode, HTTPS.** Uses a certificate authority created for that household, which each phone is told to trust once. Unlocks voice, live scanning, installing and offline use.

HTTP is never redirected to HTTPS, so a phone that has not done the trust step can still use basic mode.

## Evidence

- Taking a photo through a file input is not restricted to secure pages in the specification, Chromium or WebKit. Recording audio that way is unreliable: Chrome on Android needs a separate recorder app, and iOS opens the video recorder. So voice effectively needs HTTPS.
- Chrome on Android does use certificate authorities that the user installs. The install dialog warns "Your data won't be private", so the guide must prepare people for it.
- Self-signed certificates do not help: Chromium refuses to register a service worker on a page with a certificate error, so offline use still fails.
- The free alternatives each need something Homie avoids. A public domain with Let's Encrypt needs an account, a token and internet. Tailscale needs an app and sign-in on every phone.
- Users of similar projects report camera and QR scanning failing without HTTPS; one project built a native Android app to get around it.

Sources are in the [research report](../../reports/Homie%20free%20tools%20and%20Claude%20skills.md) and the PWA research notes.

## Consequences

**Good**

- A household can try Homie in a minute.
- No accounts, no internet, no cost in either mode.

**Costs**

- Every feature that needs HTTPS must detect when it is unavailable and hide itself with an explanation.
- The trust step on each phone is the hardest part of set-up, and the guide has to be very good.
- Still to be tested on real phones: installing the certificate on current Android and iPhone models, and whether `.local` names work on typical home routers.

## Alternatives considered

- **HTTPS required.** Rejected: too much set-up before anyone has seen the app.
- **Self-signed certificate.** Rejected: warnings on every phone, and offline use still fails.
- **A public domain or Tailscale as the default.** Kept as optional shortcuts for confident households, not the default, because they need accounts and internet.
