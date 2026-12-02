# Self-hosted PWA on a home LAN: secure contexts, free HTTPS, installability, offline, local reminders, frontend and deployment

Scope note: every source below was fetched on 30 Nov 2026. Browser claims carry the version or page date they apply to. Nothing was tested on a physical phone in this session; anything not confirmed in a primary source is marked UNVERIFIED. Licences were read from each project's LICENSE file on its default branch.

## 1. Secure contexts: which features need one, and what works over plain http://192.168.x.x

### Takeaway
`http://localhost` and `http://127.0.0.1` are secure contexts; `http://192.168.x.x` and `http://name.local` are not, so over plain LAN HTTP the phone gets no live camera or microphone (`getUserMedia`), no service worker or Cache Storage (so no offline, no push), no install prompt, no BarcodeDetector, no notifications and no passkeys. What survives on HTTP is the plain file input: photo capture works through `<input type="file" accept="image/*" capture>` on Android Chrome and iOS Safari, but audio capture through a file input is unreliable on Android and opens the video recorder on iOS. Chrome's 2025-26 changes (Local Network Access prompt, "Ask before HTTP" default) do not block a site that is itself served from a private address under default settings.

### Cited Findings

**What counts as a secure context**
- An origin is "potentially trustworthy" if its scheme is `https`, `wss` or `file`, or its host is `127.0.0.0/8`, `::1/128`, `localhost`, or ends in `.localhost`. `http://localhost` is listed as secure and `http://example.com` as not secure; private IP ranges are not in the list (page last modified 14 Sep 2026). — [MDN Secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts)
- Pages test this with `window.isSecureContext`; MDN's own example gates service worker registration on it. — [MDN Secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts)
- Chrome's service worker FAQ: "Service workers are only available to 'secure origins' (HTTPS sites, basically)" and "http://localhost is also considered a secure origin". — [Chromium service worker FAQ](https://www.chromium.org/blink/serviceworker/service-worker-faq/)

**Feature-by-feature**
- MDN's list of features restricted to secure contexts (last modified 8 Mar 2026) includes Service Workers, Barcode Detection API, Notifications API, Push API, Web Bluetooth, Web NFC API, Storage API, Web Share API, Badging API, Background Synchronization API, Web Authentication API, Async Clipboard API, Geolocation, Screen Wake Lock, Web Crypto, File System API, Web Locks and Credential Management. `MediaDevices.getUserMedia()` is listed separately as a method that requires a secure context. IndexedDB and MediaRecorder are not on the list. — [MDN features restricted to secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts/features_restricted_to_secure_contexts)
- Camera and microphone: "in insecure contexts, `navigator.mediaDevices` is `undefined`, preventing access to `getUserMedia()`. A secure context is, in short, a page loaded using HTTPS or the `file:///` URL scheme, or a page loaded from `localhost`." — [MDN getUserMedia](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)
- Cache Storage is secure-context-only in Chrome 65+, Firefox 44+ and Safari 11.1+; `getUserMedia` is secure-context-only in Chrome 53+, Firefox 68+ and Safari 11+. — [MDN browser-compat-data CacheStorage](https://github.com/mdn/browser-compat-data/blob/main/api/CacheStorage.json), [MediaDevices](https://github.com/mdn/browser-compat-data/blob/main/api/MediaDevices.json)
- Persistent storage: `StorageManager.persist()` carries MDN's secure-context header; supported in Chrome 55+, Firefox 57+, Safari 15.2+. — [MDN persist()](https://developer.mozilla.org/en-US/docs/Web/API/StorageManager/persist), [compat data](https://github.com/mdn/browser-compat-data/blob/main/api/StorageManager.json)
- Install prompts: "For a PWA to be installable it must be served using the `https` protocol, or from a local development environment using `localhost` or `127.0.0.1`" (page last modified 6 Oct 2026). `beforeinstallprompt` exists only in Chrome 44+ and Samsung Internet 5.0+; not Firefox or Safari. — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable), [compat data](https://github.com/mdn/browser-compat-data/blob/main/api/BeforeInstallPromptEvent.json)
- Web Share Target: the `share_target` manifest member "allows installed Progressive Web Apps (PWAs) to be registered as a share target", so it inherits the HTTPS install requirement. — [MDN share_target](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/share_target)
- BarcodeDetector support: Chrome for Android 83+; desktop Chrome 88+ on ChromeOS and macOS only; Edge on macOS only; Firefox no; Safari 17 behind a flag. — [compat data BarcodeDetector](https://github.com/mdn/browser-compat-data/blob/main/api/BarcodeDetector.json)
- Web NFC (`NDEFReader`): Chrome for Android 89+ only. Web Bluetooth: Chrome for Android 56+, desktop Chrome 70+ (not enabled by default on Linux); not Firefox or Safari. — [compat data NDEFReader](https://github.com/mdn/browser-compat-data/blob/main/api/NDEFReader.json), [Bluetooth](https://github.com/mdn/browser-compat-data/blob/main/api/Bluetooth.json)
- Notifications on mobile: the `Notification` constructor "throws a TypeError when called in nearly all mobile browsers"; a service worker and `ServiceWorkerRegistration.showNotification()` are required. On iOS the `Notification` interface is undefined unless the page is a web app saved to the Home Screen (16.4+). — [MDN Notification constructor](https://developer.mozilla.org/en-US/docs/Web/API/Notification/Notification), [compat data Notification](https://github.com/mdn/browser-compat-data/blob/main/api/Notification.json)
- Passkeys: WebAuthn is exposed only in secure contexts, and "Only the domain format of host is allowed" for the effective domain, so an IP-address origin cannot be a relying party even over HTTPS; `http://localhost:8000` is given as a valid origin. — [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/)

**File input with `capture` (the HTTP-compatible path)**
- The `capture` attribute on `<input type="file">` requests a new capture using `user` or `environment` facing devices, with `accept` of `image/*`, `video/*` or `audio/*`. The MDN page has no secure-context banner; desktop browsers show an ordinary file picker. — [MDN capture attribute](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/capture)
- Support: Chrome for Android 25+, Firefox for Android 79+, Safari on iOS 10+; not supported on desktop Chrome, Firefox or Safari. — [compat data input](https://github.com/mdn/browser-compat-data/blob/main/html/elements/input.json)
- The W3C HTML Media Capture Recommendation (1 Feb 2018) contains no secure-context requirement. — [W3C HTML Media Capture](https://www.w3.org/TR/html-media-capture/)
- Chrome for Android implementation: `captureImage()` is `mCapture && acceptsOnlyType(IMAGE_TYPE)` and launches `MediaStore.ACTION_IMAGE_CAPTURE` directly. Audio capture launches `MediaStore.Audio.Media.RECORD_SOUND_ACTION` only when some installed app can resolve that intent; otherwise Chrome falls back to a chooser. The file contains no secure-origin check. — [Chromium SelectFileDialog.java](https://chromium.googlesource.com/chromium/src/+/main/ui/android/java/src/org/chromium/ui/base/SelectFileDialog.java)
- iOS WebKit implementation: for `accept="audio/*"` the source says "UIImagePickerController doesn't allow audio-only recording, so show the video recorder for 'audio/*'". Photos taken with the camera "will not have an image URL. Fall back to a JPEG representation." — [WebKit WKFileUploadPanel.mm](https://github.com/WebKit/WebKit/blob/main/Source/WebKit/UIProcess/ios/forms/WKFileUploadPanel.mm)

**Recent Chrome changes for private-network HTTP sites**
- Local Network Access (LNA), Chrome 142 (stable 28 Oct 2025): "A local network request is any request from a public website to a local IP address or loopback, or from a local website (for example, an intranet) to loopback." Such requests are gated behind a permission prompt; "This permission is restricted to secure contexts", and if granted it "relaxes mixed content blocking for local network requests". — [Chrome 142 release notes](https://developer.chrome.com/release-notes/142)
- LNA mixed-content exemption applies when Chrome can tell the target is local in advance: private IP literals, `.local` hostnames, or `fetch(..., { targetAddressSpace: "local" })`. WebSockets, WebTransport and WebRTC were not gated at launch (post dated 9 Jun 2025, updated 29 Sep 2025). — [Chrome for Developers: Local Network Access](https://developer.chrome.com/blog/local-network-access)
- Chrome 154 (stable 22 Sep 2026) added a `targetAddressSpace` option for WebSockets and LNA checks for Background Fetch. — [Chrome 154 release notes](https://developer.chrome.com/release-notes/154)
- "Ask before HTTP on by default": "Chrome prompts users by default when they connect to a site over an insecure (http) connection", controllable by the `HttpsOnlyMode` policy, shipped in Chrome 154. — [Chrome 154 release notes](https://developer.chrome.com/release-notes/154)
- The default is the public-sites variant. Google's announcement (28 Oct 2025) defines private sites as "local IP addresses like 192.168.0.1, single-label hostnames, and shortlinks like intranet/" and says excluding them "significantly reduces the volume of warnings". The same post scheduled Chrome 147 (Apr 2026) to enable it first for Enhanced Safe Browsing users. — [Google Security Blog: HTTPS by default](https://security.googleblog.com/2025/10/https-by-default.html)
- Chromium's adoption guide: "`http://localhost` -- this is considered secure and will not show warnings ... local names such as `staging.local`. Non-unique hostnames, local IP addresses, and single-label hostnames will also not show warnings." Chrome remembers a click-through for 15 days and renews it on each visit; a "strict" mode (policy `force_enabled`) also warns on private sites; a user's earlier manual choice of setting is respected. — [Chromium Ask-before-HTTP adoption guide](https://chromium.googlesource.com/chromium/src/+/main/docs/security/ask-before-http/ask-before-http-adoption-guide.md)
- Conflict on timing: the announcement said Chrome 154 "in October 2026"; the release notes give a stable date of 22 Sep 2026. — [announcement](https://security.googleblog.com/2025/10/https-by-default.html); [release notes](https://developer.chrome.com/release-notes/154)

**Developer-only escape hatch**
- "You can use `chrome://flags/#unsafely-treat-insecure-origin-as-secure` to run Chrome ... which will treat that origin as secure"; the command-line form needs root or dev mode on Android and ChromeOS. Chromium presents this as a testing aid. — [Chromium: Deprecating powerful features on insecure origins](https://www.chromium.org/Home/chromium-security/deprecating-powerful-features-on-insecure-origins/)

### Inferences
- A page loaded from `http://192.168.x.x` that only calls its own origin makes no "local network request" in Chrome's definition (neither public-to-local nor local-to-loopback), so the LNA prompt should never appear for this app.
- Under Chrome's default "public sites" setting, `http://192.168.x.x` and `http://name.local` load without the HTTP interstitial. A user who chose the strict setting sees one bypassable warning, remembered for 15 days.
- Photo capture over HTTP is expected to work on both platforms because neither the spec nor the Chromium and WebKit pickers gate on secure context. This is code-reading, not a device test.
- Voice notes effectively require HTTPS on iPhones: the only non-HTTPS route records a video. On Android it depends on whether the phone has an app that answers the "record sound" intent.
- QR scanning over HTTP has to be "photograph the label, then decode the still image" (server-side, or with a JS decoder), because live scanning needs `getUserMedia`. Even on HTTPS, BarcodeDetector is absent on iOS Safari (flag only) and Firefox, so a JS decoder is needed there too.
- IndexedDB and `localStorage` still work on HTTP, but without a service worker the page itself cannot load offline, so they give no offline capability on their own.
- LNA makes a "public HTTPS shell that calls a local HTTP API" pattern possible in Chrome. It needs a hosted page, a permission prompt and Chrome 142+, so it does not fit a local-only app.

### Gaps
- No device testing: capture-over-HTTP behaviour on current Android Chrome and iOS Safari is UNVERIFIED in practice.
- Whether LNA gating for WebSockets (intent targeted Chrome 147) is live in stable is UNVERIFIED; only blink-dev intent threads were found via search ([thread](https://groups.google.com/a/chromium.org/g/blink-dev/c/O6GMKt44Ups)).
- Safari and Firefox defaults for HTTP warnings on private addresses were not researched.
- iOS "Local Network" permission prompts for third-party browsers opening LAN addresses: UNVERIFIED.
- Browser support matrix for `share_target` was not retrieved (compat-data path returned 404).
- MDN's `getUserMedia` page is internally inconsistent about the error on insecure pages (`TypeError` because `mediaDevices` is undefined, versus `NotAllowedError`); guard with `navigator.mediaDevices?.getUserMedia`.

## 2. Free trusted HTTPS on a home LAN

### Takeaway
No free method gives a certificate that phones trust for a private address without a trade: either every phone installs a local root certificate once (fully offline, no account, but scary prompts), or the server uses a public DNS name with Let's Encrypt DNS-01 or Tailscale (nothing to do per phone for DNS-01, but it needs an account, a token and a working internet connection). Self-signed certificates and Trusted Web Activities do not solve the problem. Chrome on Android does honour user-installed roots.

### Cited Findings

**Local certificate authority: mkcert**
- mkcert "is a simple tool for making locally-trusted development certificates"; for phones "you will have to install the root CA", the `rootCA.pem` file in the folder printed by `mkcert -CAROOT`. On iOS "you can either use AirDrop, email the CA to yourself, or serve it from an HTTP server", then install the profile and "enable full trust in it". The example command includes IP addresses. `rootCA-key.pem` "gives complete power to intercept secure requests from your machine. Do not share it." — [mkcert README](https://github.com/FiloSottile/mkcert)
- mkcert's latest release is dated 26 Apr 2022. — [mkcert releases](https://github.com/FiloSottile/mkcert/releases)

**Local certificate authority: Caddy's internal CA**
- "Caddy serves IP addresses and local/internal hostnames over HTTPS using self-signed certificates that are automatically trusted locally (if permitted)." Names that do not qualify for public certificates include `localhost`, `.localhost`, `.local`, `.internal`, `.home.arpa` and IP addresses. — [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- "Caddy generates its own certificate authority (CA) ... The trust chain consists of a root and intermediate certificate ... stored in Caddy's data directory at `pki/authorities/local`." "Local HTTPS does not use ACME nor does it perform any DNS validation. It works only on the local machine and is trusted only where the CA's root certificate is installed." Installing the root on other devices is "the system administrator's responsibility". — [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- Lifetimes: root 3600 days (10 years), intermediate 7 days, leaf certificates 12 hours by default, renewed automatically. `tls internal` selects the internal issuer. — [Caddy tls directive](https://caddyserver.com/docs/caddyfile/directives/tls)
- Caddy "redirects HTTP (default port 80) to HTTPS (default port 443) automatically"; `auto_https disable_redirects` turns off only the redirect. — [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https), [Caddy global options](https://caddyserver.com/docs/caddyfile/options)

**Installing a root on Android, and whether Chrome trusts it**
- Chrome's verifier on Android: "TrustStoreAndroid is an implementation of bssl::TrustStore which uses the Android cert systems to find user-added trust anchors for path building. It ignores the Android builtin trust anchors." — [Chromium trust_store_android.h](https://chromium.googlesource.com/chromium/src/+/main/net/cert/internal/trust_store_android.h)
- The Chrome Root Store has been the default on Android since Chrome 115. For TCP-based TLS the verifier "considers local trust decisions for both adding and removing trust"; for QUIC it only considers removals. Chrome on iOS cannot use it because of Apple policy. — [Chrome Root Store FAQ](https://chromium.googlesource.com/chromium/src/+/main/net/data/ssl/chrome_root_store/faq.md)
- Other Android apps do not trust user roots by default: only apps targeting Android 6.0 (API 23) and lower trust the user-added CA store by default; later apps trust `system` only unless they opt in with `<certificates src="user"/>`. — [Android Network security configuration](https://developer.android.com/privacy-and-security/security-config)
- Settings path (Pixel, "some steps only work on Android 14 and up"): Settings > Security & privacy > More security settings > Encryption & credentials > Install a certificate; the phone asks the user to set a PIN, pattern or password if none exists. — [Pixel Help: add and remove certificates](https://support.google.com/pixelphone/answer/2844832)
- The warning shown for a CA certificate is titled "Your data won't be private" and says "the certificate owner could access your data, such as passwords or credit card details, from websites you visit or apps you use"; the buttons are "Don't install" and "Install anyway". Afterwards Android can show "Network may be monitored". — [AOSP Settings strings.xml](https://android.googlesource.com/platform/packages/apps/Settings/+/refs/heads/main/res/values/strings.xml)

**Installing a root on iOS and iPadOS**
- After installing the profile, trust must be switched on separately at Settings > General > About > Certificate Trust Settings, under "Enable full trust for root certificates" (published 26 Mar 2025). — [Apple Support 102390](https://support.apple.com/en-us/102390)
- Apple's certificate rules since iOS 13: RSA keys of 2048 bits or more, SHA-2 signatures, the server's DNS name in the Subject Alternative Name (CommonName is ignored), an ExtendedKeyUsage with `id-kp-serverAuth`, and a validity of 825 days or fewer. — [Apple Support 103769](https://support.apple.com/en-us/103769)
- The 398-day limit applies to certificates from preinstalled roots and "will not affect certificates issued from user-added or administrator-added Root CAs". — [Apple Support 102028](https://support.apple.com/en-us/102028)

**Tailscale**
- Free Personal plan: "$0 Free forever", "Up to 6 users", "Unlimited user devices", for non-commercial use. — [Tailscale pricing](https://tailscale.com/pricing)
- HTTPS setup: enable MagicDNS, select "Enable HTTPS" in the admin console's DNS page, then run `tailscale cert` per machine. Certificates come from Let's Encrypt via a DNS-01 challenge that Tailscale completes; names look like `machine-name.tailNNNN.ts.net`; machine names "will be published on a public ledger" (Certificate Transparency). Certificates last 90 days; ones made with `tailscale cert` must be renewed by the user, while integrated use (for example Caddy) renews automatically (last validated 10 Dec 2025). — [Tailscale: Enabling HTTPS](https://tailscale.com/kb/1153/enabling-https)
- "Tailscale Serve requires you to enable HTTPS certificates in your tailnet" and proxies a local port such as `http://127.0.0.1:3000` to an `https://...ts.net` address inside the tailnet. — [Tailscale Serve](https://tailscale.com/kb/1312/serve)
- An account is required through an identity provider: Apple, Google, GitHub or Microsoft (or custom OIDC). — [Tailscale SSO providers](https://tailscale.com/kb/1013/sso-providers)
- Each Android phone needs the app (Android 8.0+), must "accept the prompts to install a VPN configuration" and sign in. — [Tailscale: install on Android](https://tailscale.com/kb/1079/install-android)
- Without the coordination server, existing devices keep talking until a key expires, but "New users and devices cannot be added" and "Keys cannot be refreshed". Key expiry defaults to 180 days and can be disabled per device. — [Tailscale: coordination server down](https://tailscale.com/kb/1091/what-happens-if-the-coordination-server-is-down), [Key expiry](https://tailscale.com/kb/1028/key-expiry)

**Real domain name with Let's Encrypt DNS-01, pointing at a private IP**
- DNS-01 proves control by a TXT record at `_acme-challenge.<domain>`; it "can work in scenarios that HTTP-01 can't", whereas HTTP-01 and TLS-ALPN-01 need port 80 or 443 reachable from the internet. It "only makes sense ... if your DNS provider has an API", and "putting your full DNS API credentials on your web server significantly increases the impact if that web server is hacked" (last updated 12 Feb 2026). — [Let's Encrypt challenge types](https://letsencrypt.org/docs/challenge-types/)
- Caddy: the DNS challenge "does not require any open ports, and the server requesting a certificate does not need to be externally accessible", but "Caddy needs to know the credentials to access your domain's DNS provider", through community DNS provider plugins. — [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- Let's Encrypt cannot issue for `localhost` or names not rooted in a public TLD; it recommends a self-made certificate or local root for local use (last updated 31 Jul 2025). — [Let's Encrypt: certificates for localhost](https://letsencrypt.org/docs/certificates-for-localhost/)
- Lifetimes are shrinking: 90 days today; the default profile moves to 64 days on 10 Feb 2027 and 45 days on 16 Feb 2028, with authorisation reuse falling to 7 hours. — [Let's Encrypt: 90 to 45 days](https://letsencrypt.org/2025/12/02/from-90-to-45/)
- DNS-PERSIST-01, a standing TXT record that authorises one ACME account so the DNS record need not change at each renewal, was announced as "implementing support" on 18 Feb 2026. — [Let's Encrypt: DNS-PERSIST-01](https://letsencrypt.org/2026/02/18/dns-persist-01)
- IP-address certificates (generally available 15 Jan 2026, valid 160 hours) cannot use the DNS challenge, "only the http-01 and tls-alpn-01" methods, and the use cases assume "at least one public IP address". — [Let's Encrypt: first IP certificate](https://letsencrypt.org/2025/07/01/issuing-our-first-ip-address-certificate), [general availability](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability)
- DuckDNS is "a free service which will point a DNS (sub domains of duckdns.org) to an IP of your choice", hosted on AWS. Its HTTP API takes an account token and can set a TXT record on the subdomain (`.../update?domains=...&token=...&txt=...`), which is what a DNS-01 client needs. — [DuckDNS about](https://www.duckdns.org/about.jsp), [DuckDNS spec](https://www.duckdns.org/spec.jsp)
- deSEC offers a token-authenticated REST API for DNS records. — [deSEC API docs](https://desec.readthedocs.io/en/latest/)
- Routers may refuse public names that resolve to private addresses: dnsmasq's `--stop-dns-rebind` will "Reject (and log) addresses from upstream nameservers which are in the private ranges", and OpenWrt's default config ships `option rebind_protection 1  # disable if upstream must serve RFC1918 addresses`. — [dnsmasq man page](https://thekelleys.org.uk/dnsmasq/docs/dnsmasq-man.html), [OpenWrt default dhcp.conf](https://github.com/openwrt/openwrt/blob/main/package/network/services/dnsmasq/files/dhcp.conf)

**Self-signed certificates and service workers**
- Chromium rejects a service worker script whose response has a certificate error: `if (!devtools_instrumentation::ShouldBypassCertificateErrors() && net::IsCertStatusError(response_head.cert_status) && !...HasSwitch(switches::kIgnoreCertificateErrors))` sets the error "An SSL certificate error occurred when fetching the script." — [service_worker_loader_helpers.cc](https://chromium.googlesource.com/chromium/src/+/main/content/browser/service_worker/service_worker_loader_helpers.cc), [service_worker_consts.h](https://chromium.googlesource.com/chromium/src/+/main/content/browser/service_worker/service_worker_consts.h)
- Chromium's own advice for self-signed testing is command-line flags (`--allow-insecure-localhost`, `--ignore-certificate-errors`), not clicking through the warning. — [Chromium service worker FAQ](https://www.chromium.org/blink/serviceworker/service-worker-faq/)

**mDNS `.local` names**
- Android: "Starting from November 2021, Android resolver supports mDNS .local resolution", transparently through `getaddrinfo()` for names ending in `.local`; "VPN and mobile data connections are excluded from .local resolution". — [Android DNS Resolver module](https://source.android.com/docs/core/ota/modular-system/dns-resolver)
- Chrome always uses the system resolver "For hostnames ending in '.local'". — [Chromium net/dns README](https://chromium.googlesource.com/chromium/src/+/main/net/dns/README.md)
- "Raspberry Pi OS supports multicast DNS as part of the Avahi service"; the default hostname is `raspberrypi`, reachable as `raspberrypi.local`. — [Raspberry Pi remote access docs](https://www.raspberrypi.com/documentation/computers/remote-access.html)

**Capacitor and Trusted Web Activity**
- Capacitor (MIT) serves the bundled web app from hostname `localhost` with Android scheme `https` and iOS scheme `capacitor` by default; keeping `localhost` "allows the use of Web APIs that would otherwise require a secure context" such as `getUserMedia`. `server.cleartext` notes "On Android, all cleartext traffic is disabled by default as of API 28" and is marked "not intended for use in production". — [Capacitor config](https://capacitorjs.com/docs/config)
- A Trusted Web Activity needs Digital Asset Links verification and the same criteria as Add to Home Screen; it is available in Chrome for Android 72+. — [Chrome for Developers: Trusted Web Activity](https://developer.chrome.com/docs/android/trusted-web-activity)
- The asset-links file is fetched from `/.well-known/assetlinks.json`; "For HTTPS, any connection without a certificate chain that can be verified with the trusted root list will also result in an empty statement list." — [Digital Asset Links: create a statement list](https://developers.google.com/digital-asset-links/v1/create-statement)
- Apple: without a paid membership, on-device installs use a Personal Team and "Provisioning profiles ... will expire 7 days from issuance". — [Apple Developer: compare memberships](https://developer.apple.com/support/compare-memberships/)

**Licences for the HTTPS tooling**

| Tool | Licence | Flag | Source |
|---|---|---|---|
| mkcert | BSD-3-Clause | last release Apr 2022 | [LICENSE](https://github.com/FiloSottile/mkcert/blob/HEAD/LICENSE) |
| Caddy | Apache-2.0 | none | [LICENSE](https://github.com/caddyserver/caddy/blob/HEAD/LICENSE) |
| caddy-dns/desec plugin | MIT | needs custom Caddy build | [LICENSE](https://github.com/caddy-dns/desec/blob/HEAD/LICENSE) |
| step-ca (smallstep/certificates) | Apache-2.0 | none | [LICENSE](https://github.com/smallstep/certificates/blob/HEAD/LICENSE) |
| minica | MIT | none | [LICENSE.txt](https://github.com/jsha/minica/blob/HEAD/LICENSE.txt) |
| pyca/cryptography | Apache-2.0 OR BSD-3-Clause | none | [LICENSE](https://github.com/pyca/cryptography/blob/HEAD/LICENSE) |
| lego (ACME client) | MIT | none | [LICENSE](https://github.com/go-acme/lego/blob/HEAD/LICENSE) |
| certbot | Apache-2.0 | none | [LICENSE.txt](https://github.com/certbot/certbot/blob/HEAD/LICENSE.txt) |
| acme.sh | GPL-3.0 | GPL: do not bundle | [LICENSE.md](https://github.com/acmesh-official/acme.sh/blob/HEAD/LICENSE.md) |
| Tailscale client | BSD-3-Clause | hosted service needs account and internet | [LICENSE](https://github.com/tailscale/tailscale/blob/HEAD/LICENSE) |
| Tailscale Android app | BSD-3-Clause | same | [LICENSE](https://github.com/tailscale/tailscale-android/blob/HEAD/LICENSE) |
| Headscale | BSD-3-Clause | self-hosted control server | [LICENSE](https://github.com/juanfont/headscale/blob/HEAD/LICENSE) |
| Capacitor | MIT | iOS distribution needs paid Apple programme | [LICENSE](https://github.com/ionic-team/capacitor/blob/HEAD/LICENSE) |
| Bubblewrap (TWA tool) | Apache-2.0 | TWA needs public HTTPS | [LICENSE](https://github.com/GoogleChromeLabs/bubblewrap/blob/HEAD/LICENSE) |
| deSEC stack | MIT | hosted service needs account | [LICENSE](https://github.com/desec-io/desec-stack/blob/HEAD/LICENSE) |
| python-zeroconf | LGPL-2.1-or-later | LGPL | [COPYING](https://github.com/python-zeroconf/python-zeroconf/blob/HEAD/COPYING) |

### Inferences

Options ranked from least to most setup friction for a non-technical household (my synthesis of the findings above):

| Rank | Option | Work on each phone | Work on the server | Internet / account | What you get |
|---|---|---|---|---|---|
| 0 | Stay on plain HTTP | none | none | none | degraded features only (section 1) |
| 1 | Public DNS name + Let's Encrypt DNS-01 (DuckDNS or deSEC) | none | create DNS account, paste token, run an ACME client; keep the A record on the LAN IP | account and API token; internet for issuance, every renewal and every DNS lookup | publicly trusted HTTPS in every browser, guests included |
| 2 | Local CA (Caddy `tls internal`, or a CA the app generates itself) | install root, accept warning, set a screen lock if absent (Android); install profile then toggle full trust (iOS) | none beyond enabling it | none | full features in Chrome on Android and Safari on iOS, fully offline |
| 3 | Tailscale | install app, accept VPN, sign in; re-authenticate every 180 days unless disabled | install, enable MagicDNS and HTTPS, `tailscale serve` | account via Google, Apple, Microsoft or GitHub; internet for sign-in and certificates | publicly trusted HTTPS that also works away from home |
| 4 | Android wrapper app (Capacitor) | sideload an APK | the project must build, sign and update an APK | none at run time | Android only in practice; adds native local notifications |
| 5 | Chrome insecure-origin flag | set a flag in `chrome://flags` | none | none | Chrome only; a developer testing aid |
| avoid | Self-signed leaf, TWA, shared public wildcard certificate | | | | see section 8 |

- Least friction overall is option 1, because family members and guests do nothing. It breaks three stated constraints (account, API token, internet), and when the home internet is down phones cannot resolve the name at all, so it can only be an opt-in.
- Least friction among options that are free, offline and account-free is option 2. The cost is a frightening Android dialog ("Your data won't be private") and a two-place iOS procedure, once per phone.
- For a shipped product, Caddy's internal CA or an app-generated CA suits better than mkcert: mkcert describes itself as a development tool and has had no release since 2022, while Caddy renews its 12-hour leaf certificates by itself. An app-generated CA (via `cryptography`) served directly by Uvicorn removes a moving part but makes the app responsible for renewal; leaf certificates should stay at or under 825 days with a SAN and the serverAuth EKU to satisfy iOS.
- Keep an HTTP listener alive next to HTTPS and do not auto-redirect or send HSTS, because a phone that has not yet trusted the root must still reach the onboarding page and the fallback mode. With Caddy that means `auto_https disable_redirects`.
- The HTTPS origin should be a stable name, not a DHCP address: installed PWAs, service workers and IndexedDB (including any unsent offline queue) are bound to the origin, so an IP change orphans them. A `.local` name with a DHCP reservation as backup is the offline-friendly choice; note that Android skips `.local` lookups while a VPN is active.
- Let's Encrypt IP certificates are no help: validation must reach the address from the internet, which is impossible for RFC 1918 addresses.
- A TWA cannot wrap a LAN-only server because asset-link verification needs a certificate chain to a publicly trusted root. A Capacitor wrapper gives a secure context for bundled pages, but calling `http://192.168.x.x` from it needs cleartext and mixed-content exceptions that Capacitor labels non-production.
- Graceful degradation when only HTTP is available: detect `window.isSecureContext`, `navigator.mediaDevices` and `'serviceWorker' in navigator` at start-up and switch UI paths rather than failing. Use file-input capture for photos; decode QR codes from a captured still; offer audio through a file input on Android with a typed-note fallback, and hide or relabel it on iOS; show reminders inside the app only; state plainly that the app works on home Wi-Fi only; offer an "Enable full mode" guide. Session cookies must omit the `Secure` attribute in this mode.

### Gaps
- Firefox for Android trusting user-installed roots is UNVERIFIED: only community posts describe a hidden "Use third party CA certificates" setting ([Mozilla Connect thread](https://connect.mozilla.org/t5/ideas/allow-personal-certificates-in-firefox-mobile/idc-p/44199)). Samsung Internet was not checked.
- Whether iOS accepts an IP address in the SAN under a user-trusted root is UNVERIFIED (Apple's page mentions DNS names only).
- iOS resolving `.local` names in Safari is expected (Bonjour) but no Apple source was fetched: UNVERIFIED.
- Android versions: a secondary article reports `.local` resolution working on Android 12 and not backported to 10 or 11 ([Esper blog](https://www.esper.io/blog/android-dessert-bites-26-mdns-local-47912385)); not confirmed in primary docs.
- Whether Android still allows installing a CA straight from a browser download, or only through Settings, is UNVERIFIED.
- Behaviour of Indian ISP-supplied routers regarding DNS rebinding protection is unknown.
- deSEC's free-tier terms, DuckDNS sign-in methods and limits, and the `caddy-dns/duckdns` plugin licence (no LICENSE file found) are UNVERIFIED.
- DNS-PERSIST-01 production availability as of Nov 2026 is UNVERIFIED.
- mkcert's leaf validity period and Caddy's exact root file name (commonly `root.crt`) were not confirmed in the pages read.
- Service worker behaviour with certificate errors in Safari and Firefox was not checked; only Chromium source was read.

## 3. Installability today (Android, desktop, iOS and iPadOS, Firefox)

### Takeaway
A service worker is no longer required for installation in Chromium, but HTTPS and a manifest with name, 192 px and 512 px icons, `start_url` and a standalone-type `display` still are. On iOS 26 and later any site added to the Home Screen opens as a web app by default, manifest or not. On Android only Chrome (with Google Mobile Services) and Samsung Internet create a real WebAPK, and that is minted by a cloud server; everything else gets a shortcut.

### Cited Findings

**Chromium (Chrome for Android, desktop Chrome and Edge)**
- Manifest requirements: `name` or `short_name`; `icons` containing 192 px and 512 px; `start_url`; `display` and/or `display_override`; `prefer_related_applications` false or absent (last modified 6 Oct 2026). — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)
- `display` "must be one of fullscreen, standalone, minimal-ui, or window-controls-overlay"; the page must "Be served over HTTPS"; for the prompt the user must have clicked or tapped once and viewed the page for at least 30 seconds. — [web.dev install criteria](https://web.dev/articles/install-criteria)
- Service worker: "we have removed the requirement to have a service worker that implements the fetch() method for installation from the menu, since version 108 on mobile and 112 on Desktop." — [Chrome for Developers: installability criteria](https://developer.chrome.com/blog/update-install-criteria)
- MDN agrees: "While not a requirement for a PWA to be installable, many PWAs use service workers to provide an offline experience." — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)
- "Users can install your web app even if it doesn't meet the installability criteria in Chrome." — [web.dev Learn PWA: installation](https://web.dev/learn/pwa/installation)
- `id`: "a unique identifier for your web application"; if missing or invalid "the `start_url` value is used"; a leading `/` is recommended. — [MDN manifest id](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/id)

**Android specifics**
- "A WebAPK is an Android package (APK) created by a trusted provider of the user's device, typically in the cloud, on a WebAPK minting server", used by Chrome on devices with Google Mobile Services and by Samsung Internet on Samsung devices. — [web.dev Learn PWA: installation](https://web.dev/learn/pwa/installation)
- Firefox, Edge, Opera, Brave and Samsung Internet on non-Samsung devices create shortcuts; "Google Chrome will too if the minting service is unavailable or your PWA doesn't meet installation requirements." — [web.dev Learn PWA: installation](https://web.dev/learn/pwa/installation)
- MDN describes the non-WebAPK case as "a browser-badged home-screen shortcut that opens the site in the browser". — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)

**Desktop**
- Chromium browsers install manifest PWAs on all desktop systems; Safari supports Add to Dock on macOS Sonoma (Safari 17) and later "for any web app with or without a manifest file"; "Firefox does not support installing PWAs using a manifest file." — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)
- Firefox 143 (Sep 2025): "On Windows, Firefox now supports running websites as web apps pinned directly to the taskbar." — [Firefox 143 release notes](https://www.mozilla.org/en-US/firefox/143.0/releasenotes/)
- Conflict: web.dev's installation page still says Safari for macOS "does not support installability"; MDN (Oct 2026) is the newer statement. — [web.dev](https://web.dev/learn/pwa/installation); [MDN](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)

**iOS and iPadOS**
- No install prompt: `beforeinstallprompt` "is not supported on iOS". "On iOS 16.4 and later, PWAs can be installed from the Share menu in Safari, Chrome, Edge, Firefox, and Orion." — [MDN Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)
- iOS 26 (announced 9 Jun 2025): "By default, every website added to the Home Screen opens as a web app"; users can turn off "Open as Web App"; "nothing is required beyond the basics of an HTML file and a URL". — [WebKit: News from WWDC25](https://webkit.org/blog/16993/news-from-wwdc25-web-technology-coming-this-fall-in-safari-26-beta/)
- Push: iOS 16.4 added Web Push for Home Screen web apps only, with permission requested "in response to direct user interaction", delivered through Apple Push Notification service (servers must allow `*.push.apple.com`). The same release added the Badging API, manifest `id`, and Add to Home Screen from third-party browsers (16 Feb 2023). — [WebKit: Web Push for web apps on iOS](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)
- iOS 18.4 added Declarative Web Push for Home Screen web apps (no service worker needed to display), WebM/Opus and fragmented MP4 output in MediaRecorder, and Screen Wake Lock in Home Screen web apps (31 Mar 2025). — [WebKit features in Safari 18.4](https://webkit.org/blog/16574/webkit-features-in-safari-18-4/)
- Background Sync and Periodic Background Sync are not implemented in Safari or Firefox. — [compat data SyncManager](https://github.com/mdn/browser-compat-data/blob/main/api/SyncManager.json), [PeriodicSyncManager](https://github.com/mdn/browser-compat-data/blob/main/api/PeriodicSyncManager.json)
- Camera in standalone mode: WebKit bug 185448, "getUserMedia not working in apps added to home screen that run in standalone mode", was resolved fixed on 6 Feb 2020, with commenters confirming it "works fine (again) as of iOS 13.4 beta 1". — [WebKit bug 185448](https://bugs.webkit.org/show_bug.cgi?id=185448)
- Storage (Safari 17+): an origin may use up to 60% of disk in a browser app, and a Home Screen web app "has the same origin quota"; eviction is least-recently-used; `persist()` is granted "based on heuristics like whether the website is opened as a Home Screen Web App" (10 Aug 2023). — [WebKit: updates to storage policy](https://webkit.org/blog/14403/updates-to-storage-policy/)
- The seven-day cap: Safari deletes "all of a website's script-writable storage after seven days of Safari use without user interaction on the site", including IndexedDB and service worker registrations and cache. Home Screen web apps "have their own counter of days of use" and "We do not expect the first-party in such a web application to have its website data deleted." — [WebKit: full third-party cookie blocking and more](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/)
- Safari 27 beta (8 Jun 2026) added the Service Worker static routing API; the Safari 27.1 and 27.2 announcements list no Home Screen web app changes in their summaries. — [WebKit: News from WWDC26](https://webkit.org/?p=17967), [WebKit blog index](https://webkit.org/blog/)

### Inferences
- On an HTTP-only LAN origin, Android users can still add a home-screen shortcut and iOS 26+ users can still "Add to Home Screen" as a web app, but with no service worker neither has offline support. Treat that as a launcher icon, not an installed PWA.
- WebAPK installation is a cloud call: Chrome asks a Google minting server to build the APK. A strictly local deployment should expect, and be content with, the shortcut fallback when the phone has no internet at install time.
- iPhone users should be told to add the app to the Home Screen: it is the precondition for push and badges, it improves the odds of persistent storage, and it takes the app out of Safari's seven-day deletion counter.
- Set `id` and `start_url` explicitly and never change the origin, so reinstalling or renaming does not create duplicate apps.
- Because every iOS browser uses WebKit (outside the EU carve-out MDN mentions), Chrome and Firefox on iPhone follow the Safari rules above.

### Gaps
- Whether WebAPK minting succeeds for an origin that is only reachable on the LAN and uses a private CA is UNVERIFIED.
- The iOS 26 "every site is a web app" behaviour is from a beta-period post; it was not re-checked on a shipping device.
- Camera and microphone permission persistence in iOS standalone web apps (repeat prompts) was not researched.
- Firefox for Android's current install experience was taken from MDN only.

## 4. Offline when the phone leaves home Wi-Fi

### Takeaway
Offline needs HTTPS, because the service worker and Cache Storage that make the app shell load without the server are secure-context-only. Cache the shell in Cache Storage, keep a read-only inventory copy and an outbox of pending writes in IndexedDB, and run your own replay loop: the Background Sync API is Chromium-only and fires when the phone has any connectivity, not when the home server is reachable.

### Cited Findings
- Service workers and Cache Storage are secure-context-only; IndexedDB is not on MDN's restricted list. — [MDN features restricted to secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts/features_restricted_to_secure_contexts), [compat data CacheStorage](https://github.com/mdn/browser-compat-data/blob/main/api/CacheStorage.json)
- Background Sync lets a web app "defer tasks so that they can be run in a service worker once the user has a stable network connection"; `SyncManager` is marked experimental. Support: Chrome 49+, Samsung Internet 4.0+; not Firefox, not Safari. — [MDN Background Synchronization API](https://developer.mozilla.org/en-US/docs/Web/API/Background_Synchronization_API), [compat data ServiceWorkerRegistration](https://github.com/mdn/browser-compat-data/blob/main/api/ServiceWorkerRegistration.json)
- Workbox Background Sync stores failed requests in IndexedDB and retries them "when the browser thinks connectivity is restored"; "In browsers that don't natively support the BackgroundSync API, Workbox Background Sync will automatically attempt a replay whenever your service worker starts up." Its example sets `maxRetentionTime: 24 * 60` (24 hours). — [Chrome for Developers: workbox-background-sync](https://developer.chrome.com/docs/workbox/modules/workbox-background-sync)
- Periodic Background Sync (Chrome 80+): "a web app can only use periodic background sync after a person has installed it on their device, and has launched it as a distinct application". It is throttled by a site engagement score, and "The background sync activity only occurs on a network that the device has previously connected to." — [Chrome for Developers: periodic background sync](https://developer.chrome.com/docs/capabilities/periodic-background-sync)
- Quotas: Chromium allows an origin up to 60% of total disk; Firefox the smaller of 10% of disk or 10 GiB in best-effort mode; Safari about 60% for browser apps and Home Screen web apps. Best-effort data is evicted least-recently-used under storage pressure; persistent origins are skipped; proactive eviction of unused origins "happens only in Safari". — [MDN Storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)
- Persistence requests: Firefox shows a permission popup; Safari and Chromium decide automatically from interaction history. — [MDN Storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)

**Libraries**

| Library | Version (release date) | Licence | Source |
|---|---|---|---|
| Workbox | 7.4.1 (5 May 2026) | MIT | [LICENSE](https://github.com/GoogleChrome/workbox/blob/HEAD/LICENSE), [releases](https://github.com/GoogleChrome/workbox/releases) |
| idb | 8.0.4 (6 Oct 2026) | ISC | [LICENSE](https://github.com/jakearchibald/idb/blob/HEAD/LICENSE), [releases](https://github.com/jakearchibald/idb/releases) |
| Dexie.js | 4.4.7 (23 Oct 2026) | Apache-2.0 | [LICENSE](https://github.com/dexie/Dexie.js/blob/HEAD/LICENSE), [releases](https://github.com/dexie/Dexie.js/releases) |
| localForage | not checked | Apache-2.0 | [LICENSE](https://github.com/localForage/localForage/blob/HEAD/LICENSE) |
| PouchDB | not checked | Apache-2.0 | [LICENSE](https://github.com/pouchdb/pouchdb/blob/HEAD/LICENSE) |

### Inferences
- Recommended shape: precache the app shell (HTML, JS, CSS, icons) in Cache Storage; on each successful sync store the inventory and small thumbnails in IndexedDB and render from there first; send every write through an IndexedDB outbox.
- Do not rely on the `sync` event or `navigator.onLine` to mean "home server reachable". A phone on mobile data is online yet cannot reach `192.168.x.x`. Probe the server (a short-timeout request to a ping endpoint) on app open, on `visibilitychange`, on the `online` event and from a manual "Sync now" button, and treat Background Sync as an optional accelerator on Chromium.
- Conflict handling for a household inventory can stay simple: client-generated UUIDs so offline-created items never collide; an idempotency key per queued write so replays are harmless; a per-record version or `updated_at` checked by the server; last-write-wins per field, with a visible "changed by someone else" notice instead of silent overwrite; tombstones for deletes.
- Queue photo and audio blobs in IndexedDB with the pending write and upload on replay; call `navigator.storage.persist()` after the first meaningful use so the queue is not evictable.
- On iPhones the unsent queue is only safe if the app is on the Home Screen, because Safari's seven-day rule can otherwise delete IndexedDB and the service worker.
- idb (ISC, tiny) is enough for an outbox and a key-value cache; Dexie (Apache-2.0) is worth it only if the client needs indexed queries. A hand-written service worker of a few dozen lines avoids Workbox's build tooling.

### Gaps
- Chrome's retry count and back-off for failed `sync` events were not confirmed in a primary source.
- No source was found on conflict-resolution practice specific to LAN-only PWAs; the scheme above is design reasoning.
- IndexedDB blob-storage reliability on current iOS was not checked.

## 5. Reminders without a cloud service

### Takeaway
Standard Web Push cannot be local: every browser delivers through its vendor's push service, so both server and phone need internet. The only fully local push to a phone is a companion app holding a connection to the home server: self-hosted ntfy or Gotify on Android. On iPhones nothing delivers instantly without Apple's push service. The dependable baseline is an in-app "expiring soon" list plus a badge when the app is opened.

### Cited Findings
- Web Push: a subscription consists of "an endpoint and the encryption key"; the endpoint belongs to the browser's push service. Message content is encrypted between application server and browser (RFC 8291 "provides confidentiality and integrity for messages sent from an application server to a user agent"). — [MDN Push API](https://developer.mozilla.org/en-US/docs/Web/API/Push_API), [RFC 8291](https://www.rfc-editor.org/rfc/rfc8291)
- Push and `showNotification` on iOS work only in web apps saved to the Home Screen (16.4+), via Apple Push Notification service. — [compat data PushManager](https://github.com/mdn/browser-compat-data/blob/main/api/PushManager.json), [WebKit Web Push post](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)
- Scheduling a notification locally in the browser is not available: "The development of Notification Triggers API ... has ended." — [Chrome for Developers: Notification Triggers](https://developer.chrome.com/docs/web-platform/notification-triggers)
- Badging: `navigator.setAppBadge` is supported for installed web apps on desktop Chrome 81+ (Windows, macOS), Safari 17+ on macOS and iOS 16.4+ Home Screen web apps; not on Chrome for Android or Firefox. — [compat data Navigator](https://github.com/mdn/browser-compat-data/blob/main/api/Navigator.json)

**ntfy (self-hosted)**
- Android: "Instant delivery ... is achieved with a foreground service", shown as a permanent notification. The app "won't use Firebase for any self-hosted servers, and not at all in the F-Droid flavor". The docs describe a link form that uses "HTTP instead of HTTPS as topic URL" and in-app certificate management for "a self-hosted ntfy server with a self-signed certificate". — [ntfy phone docs](https://docs.ntfy.sh/subscribe/phone/)
- iOS: "iOS heavily restricts background processing, which sadly makes it impossible to implement instant push notifications without a central server." With `upstream-base-url: "https://ntfy.sh"` the self-hosted server forwards a poll request (message ID only) to ntfy.sh, which reaches the phone via Firebase and APNs; without it "delivery can take hours". — [ntfy config docs](https://docs.ntfy.sh/config/)
- Scheduled delivery: "You can delay the delivery of messages ... to send yourself reminders", by timestamp, duration or natural language; "the minimum delay you can set is 10 seconds and the maximum delay is 3 days", configurable with `message-delay-limit`. — [ntfy publish docs](https://docs.ntfy.sh/publish/)
- The server is "a statically linked binary ... We support amd64, armv7 and arm64." Its web app is a PWA, but "for self-hosted servers, Web Push must be configured for the PWA to work". — [ntfy install docs](https://docs.ntfy.sh/install/), [ntfy PWA docs](https://docs.ntfy.sh/subscribe/pwa/)

**Gotify**
- A self-hosted server to "send messages via REST-API" and "receive messages via WebSocket"; the README lists an Android app and no iOS client. Multi-arch Docker images cover amd64, i386, arm64, armv7 and riscv64. — [Gotify server README](https://github.com/gotify/server), [Gotify install docs](https://gotify.net/docs/install)

**Apprise**
- A Python library that sends one notification to many services through URLs, including `ntfy://`, `gotify://`, `hassio://` (Home Assistant) and e-mail. — [Apprise README](https://github.com/caronc/apprise)

**Home Assistant**
- Companion app "Local Push uses the WebSocket API to deliver notifications to your device instead of using Apple's Push Notification Service or Google's Firebase Cloud Messaging"; it "will only occur when connected via Internal URL, and requires configuring SSIDs"; Android keeps a persistent-connection notification. — [Home Assistant Companion: Local Push](https://companion.home-assistant.io/docs/notifications/notification-local/)

**Native wrapper**
- Capacitor's Local Notifications plugin can "schedule device notifications locally (i.e. without a server sending push notifications)"; Android 13 needs a notification permission, and exact timing from Android 12 needs `SCHEDULE_EXACT_ALARM`. — [Capacitor Local Notifications](https://capacitorjs.com/docs/apis/local-notifications)

**Licences**

| Tool | Latest release | Licence | Flag | Source |
|---|---|---|---|---|
| ntfy server | 2.38.3 (27 Nov 2026) | dual Apache-2.0 / GPLv2 | choose Apache-2.0; GPL option exists | [README licence section](https://github.com/binwiederhier/ntfy#license) |
| ntfy Android app | not checked | Apache-2.0 | none | [LICENSE](https://github.com/binwiederhier/ntfy-android/blob/HEAD/LICENSE) |
| ntfy iOS app | not checked | MIT | instant delivery needs ntfy.sh and APNs | [LICENSE](https://github.com/binwiederhier/ntfy-ios/blob/HEAD/LICENSE) |
| Gotify server | 3.1.1 (15 Sep 2026) | MIT | no iOS app | [LICENSE](https://github.com/gotify/server/blob/HEAD/LICENSE) |
| Gotify Android | 2.10.1 (6 Jul 2026) | MIT | none | [LICENSE](https://github.com/gotify/android/blob/HEAD/LICENSE) |
| Apprise | 2.3.0 (20 Nov 2026) | BSD-2-Clause | none | [LICENSE](https://github.com/caronc/apprise/blob/HEAD/LICENSE) |
| Home Assistant core | 2026.12 beta (26 Nov 2026) | Apache-2.0 | heavy dependency | [LICENSE.md](https://github.com/home-assistant/core/blob/HEAD/LICENSE.md) |
| Home Assistant Android / iOS apps | not checked | Apache-2.0 | none | [Android](https://github.com/home-assistant/android/blob/HEAD/LICENSE.md), [iOS](https://github.com/home-assistant/iOS/blob/HEAD/LICENSE.md) |
| pywebpush | not checked | MPL-2.0 | weak copyleft; needs vendor push services | [LICENSE](https://github.com/web-push-libs/pywebpush/blob/main/LICENSE) |
| Capacitor plugins | not checked | MIT | needs a native app | [LICENSE](https://github.com/ionic-team/capacitor-plugins/blob/main/local-notifications/LICENSE) |

### Inferences

Practicality, most to least suitable for this app:
1. In-app reminders: the server computes "expiring soon" and the app shows a list and count whenever it is opened. Works on HTTP, on every phone, with no permission prompt. It is passive, so it only helps people who open the app.
2. Optional ntfy topic per household: true local push on Android with no internet, plus built-in scheduling up to three days ahead (raise `message-delay-limit` or let the app's own scheduler publish at the due time). Costs a second server process and a second app on each phone, and iPhones get delayed delivery unless the household accepts the ntfy.sh relay (an internet call that carries only a message ID).
3. Opt-in Web Push with self-generated VAPID keys: free, no account or API key, content encrypted end to end, but it needs HTTPS, an installed app on iOS, and internet on both server and phone, so it must be off by default.
4. A pluggable notifier (Apprise-style URL in settings) lets households that already run Gotify, Home Assistant or e-mail use them without the app shipping any of it. E-mail digests need an SMTP relay, which means an account and internet.
5. A Capacitor Android wrapper would give real scheduled local notifications, at the cost of maintaining a native app.
- Periodic Background Sync is not a reminder mechanism: installed Chromium apps only, engagement-gated, no timing guarantee.

### Gaps
- Battery optimisation on Xiaomi, Realme, Vivo, Oppo and Samsung phones commonly kills long-running background connections; its effect on ntfy and Gotify delivery was not researched (UNVERIFIED).
- Whether the ntfy iOS app accepts plain-HTTP self-hosted servers was not confirmed.
- UnifiedPush was noted in ntfy's docs but not evaluated.
- No primary source was fetched naming each browser's push service; the dependence on vendor services is taken from the Push API model and WebKit's APNs statement.

## 6. Frontend choices, images and HEIC

### Takeaway
Everything on the shortlist is permissively licensed and can be vendored as static files with no build step, except Svelte 5, which needs a compiler. Two findings change the picture: Pico CSS was declared unmaintained (v2.1.1 is final, repositories archived), and the `pillow-heif` binary wheels are GPLv2 because they bundle x265. Resize photos in the browser before upload; that also converts iPhone HEIC to JPEG on the device.

### Cited Findings

**Frameworks and CSS**

| Option | Latest release | Licence | Build step | Source |
|---|---|---|---|---|
| htmx | 4.0.2 (18 Nov 2026); 2.0.11 still released (1 Nov 2026) | 0BSD | none: "dependency-free ... as simple as adding a `<script>`" | [LICENSE](https://github.com/bigskysoftware/htmx/blob/HEAD/LICENSE), [docs](https://htmx.org/docs/), [releases](https://github.com/bigskysoftware/htmx/releases) |
| Alpine.js | 3.17.5 (20 Oct 2026) | MIT | none: "Include the following `<script>` tag" | [LICENSE.md](https://github.com/alpinejs/alpine/blob/HEAD/LICENSE.md), [installation](https://alpinejs.dev/essentials/installation) |
| Lit | 3.x | BSD-3-Clause | none with the "pre-built, single-file bundles ... standard JavaScript modules with no dependencies" | [LICENSE](https://github.com/lit/lit/blob/HEAD/LICENSE), [getting started](https://lit.dev/docs/getting-started/) |
| Preact | 11.2.0 (6 Nov 2026) | MIT | none: "Preact fully supports building applications without" build tools, via import maps | [LICENSE](https://github.com/preactjs/preact/blob/HEAD/LICENSE), [no-build guide (v10)](https://preactjs.com/guide/v10/no-build-workflows/) |
| htm | not checked | Apache-2.0 | none | [LICENSE](https://github.com/developit/htm/blob/HEAD/LICENSE) |
| Svelte | 5.59.2 (25 Nov 2026) | MIT | required: docs point to SvelteKit or Vite, where "`npm run build` will generate HTML, JS, and CSS files" | [LICENSE.md](https://github.com/sveltejs/svelte/blob/HEAD/LICENSE.md), [getting started](https://svelte.dev/docs/svelte/getting-started) |
| Pico CSS | 2.1.1 (15 Mar 2025), final | MIT | none | [LICENSE.md](https://github.com/picocss/pico/blob/HEAD/LICENSE.md), [maintenance notice](https://picocss.com/docs/maintenance) |

- Pico: "Pico CSS is no longer maintained. v2.1.1 is the final release ... The repositories are archived. No new issues, PRs or releases ... Pico CSS is MIT licensed. You're free to fork it." npm, the CDN and the website "stay online for the long term". — [Pico maintenance notice](https://picocss.com/docs/maintenance)
- htmx's own docs advise against CDNs in production and show the self-hosted form `<script src="/path/to/htmx.min.js">`. Conflict: that docs page still says "the latest version of htmx is 2.x" while the GitHub release marked Latest is v4.0.2, whose core asset is named `htmax.js`. — [htmx docs](https://htmx.org/docs/); [htmx releases](https://github.com/bigskysoftware/htmx/releases)
- The Preact guide read here is for v10 although v11.2.0 is the current release. — [Preact no-build guide](https://preactjs.com/guide/v10/no-build-workflows/); [Preact releases](https://github.com/preactjs/preact/releases)

**QR decoding fallbacks (BarcodeDetector is missing on iOS Safari and Firefox)**

| Library | Latest release | Licence | Source |
|---|---|---|---|
| barcode-detector polyfill (Sec-ant) | 3.2.5 (24 Nov 2026) | MIT | [LICENSE](https://github.com/Sec-ant/barcode-detector/blob/HEAD/LICENSE) |
| zxing-wasm | not checked | MIT | [LICENSE](https://github.com/Sec-ant/zxing-wasm/blob/HEAD/LICENSE) |
| qr-scanner (nimiq) | no release feed | MIT | [LICENSE](https://github.com/nimiq/qr-scanner/blob/HEAD/LICENSE) |
| jsQR | no release feed | Apache-2.0 | [LICENSE](https://github.com/cozmo/jsQR/blob/HEAD/LICENSE) |
| zxing-js/library | 0.23.0 (29 Apr 2026) | Apache-2.0 | [LICENSE](https://github.com/zxing-js/library/blob/HEAD/LICENSE) |
| html5-qrcode | 2.3.8 (15 Apr 2023) | Apache-2.0 | [LICENSE](https://github.com/mebjas/html5-qrcode/blob/HEAD/LICENSE) |
| zxing-cpp (server side) | not checked | Apache-2.0 | [LICENSE](https://github.com/zxing-cpp/zxing-cpp/blob/HEAD/LICENSE) |

**Client-side resize and orientation**
- `createImageBitmap()` accepts `resizeWidth`, `resizeHeight`, `resizeQuality` and `imageOrientation` (`from-image`, `flipY`, `none`). — [MDN createImageBitmap](https://developer.mozilla.org/en-US/docs/Web/API/Window/createImageBitmap)
- CSS `image-orientation` has `from-image` as its "Default initial value. The EXIF information contained in the image is used to rotate the image appropriately." — [MDN image-orientation](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/image-orientation)
- Client resize helpers, all MIT: [pica](https://github.com/nodeca/pica/blob/HEAD/LICENSE), [Compressor.js](https://github.com/fengyuanchen/compressorjs/blob/HEAD/LICENSE), [browser-image-compression](https://github.com/Donaldcwl/browser-image-compression/blob/HEAD/LICENSE), [heic2any](https://github.com/alexcorvi/heic2any/blob/HEAD/LICENSE.md).

**HEIC from iPhones**
- Camera captures through a file input fall back to a JPEG representation on iOS. — [WebKit WKFileUploadPanel.mm](https://github.com/WebKit/WebKit/blob/main/Source/WebKit/UIProcess/ios/forms/WKFileUploadPanel.mm)
- Library picks: iOS used to transcode HEIC to JPEG unconditionally; WebKit bug 267277, "[iOS] Avoid transcoding images on file inputs unless the set of image types is explicitly restricted", was fixed on 5 Mar 2024 to match macOS, which transcodes only when the accepted types are restricted and exclude HEIC. — [WebKit bug 267277](https://bugs.webkit.org/show_bug.cgi?id=267277)
- Safari 27 beta notes (8 Jun 2026): "Fixed an issue where HEIC images were incorrectly converted to JPEG when uploaded via drag-and-drop or file input." — [WebKit: News from WWDC26](https://webkit.org/?p=17967)
- A December 2025 report says `accept="image/*,image/heic"` turned PNG and JPEG picks into HEIC before upload. This was seen only in a search summary; the bug page and its status were not opened. — [WebKit bug 303803](https://bugs.webkit.org/show_bug.cgi?id=303803)

**Server-side thumbnails**
- Pillow: `ImageOps.exif_transpose(image)`: "If an image has an EXIF Orientation tag, other than 1, transpose the image accordingly, and remove the orientation data." — [Pillow ImageOps](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html)
- pillow-heif: "source code is licensed under the BSD-3-Clause license ... License for 'pillow-heif' binary wheels: GPLv2, due to base library licenses", bundling libheif (LGPLv3), libde265 (LGPLv3) and x265 (GPLv2). Wheels exist for x86_64 and aarch64, CPython 3.11 to 3.15. — [pillow-heif LICENSES_bundled.txt](https://github.com/bigcat88/pillow_heif/blob/master/LICENSES_bundled.txt), [README](https://github.com/bigcat88/pillow_heif)
- The lighter decode-only `pi-heif` "is discontinued"; its final wheels bundle a libheif with a heap-overflow CVE triggered "by decoding a crafted HEIC file". — [pillow-heif README](https://github.com/bigcat88/pillow_heif)

| Library | Latest release | Licence | Flag | Source |
|---|---|---|---|---|
| Pillow | 13.0.0 (17 Oct 2026) | MIT-CMU ("Like PIL, Pillow is licensed under the open source MIT-CMU License") | none | [LICENSE](https://github.com/python-pillow/Pillow/blob/HEAD/LICENSE) |
| pyvips | 3.2.0 (29 Aug 2026) | MIT | binds to LGPL libvips | [LICENSE.txt](https://github.com/libvips/pyvips/blob/HEAD/LICENSE.txt) |
| libvips | not checked | LGPL-2.1-or-later | LGPL: link dynamically | [LICENSE](https://github.com/libvips/libvips/blob/HEAD/LICENSE) |
| pillow-heif | 1.9.0 (24 Nov 2026) | BSD-3-Clause source; GPLv2 wheels | GPL in binary form | [LICENSES_bundled.txt](https://github.com/bigcat88/pillow_heif/blob/master/LICENSES_bundled.txt) |
| libheif / libde265 | not checked | LGPL (library) | LGPL | [libheif COPYING](https://github.com/strukturag/libheif/blob/HEAD/COPYING), [libde265 COPYING](https://github.com/strukturag/libde265/blob/HEAD/COPYING) |

### Inferences
- For an offline-first app that must render the inventory from IndexedDB, a client-rendered approach fits better than htmx, whose model is server-returned HTML fragments. Vanilla JS with web components, optionally with a vendored Lit bundle or Preact plus htm, keeps the no-build promise. Alpine suits small interactive touches. Svelte 5 conflicts with "no build step".
- Self-host every script and stylesheet: a CDN link breaks both the offline requirement and the no-cloud-calls rule.
- Pico remains usable as a frozen, vendored MIT stylesheet, but it should not be a dependency the project expects upstream fixes from; a small hand-written stylesheet is the lower-risk default.
- Client-side resize before upload solves three problems at once: smaller uploads on slow Wi-Fi, EXIF orientation baked into pixels, and HEIC turned into JPEG on iPhones (Safari decodes HEIC natively). Draw to a canvas at about 1600 px on the long edge and export JPEG. Keep a server path for originals because Chrome on Android cannot decode HEIC.
- Server side, always call `exif_transpose` before thumbnailing, because uploads that skipped the client resize still carry orientation tags.
- HEIC on the server without GPL: avoid shipping `pillow-heif` wheels inside an MIT-labelled image or bundle; either make HEIC decoding an optional extra the user installs, or use pyvips with the distribution's libvips and libheif packages (LGPL, dynamically linked), or reject HEIC with a clear message when client conversion was not possible. This is a licence-hygiene judgement, not legal advice.
- Record audio with `MediaRecorder` and accept both WebM/Opus and MP4/AAC on the server, choosing with `MediaRecorder.isTypeSupported()`.

### Gaps
- Safari support for the `createImageBitmap` resize options, and the exact versions where canvas drawing honours EXIF orientation, were not confirmed (UNVERIFIED); feature-detect and fall back to an `<img>` plus canvas.
- Which `accept` value reliably yields JPEG from the iOS photo library in Safari 27 is unsettled; it needs a device test.
- Maintained alternatives to Pico were not researched.
- htmx 4's installation details and compatibility with 2.x were only seen through the release list.
- Default audio container per browser (other than Safari 18.4's additions) was not verified.
- Whether heic2any bundles LGPL code was not checked.

## 7. Deployment on a laptop or Raspberry Pi 5

### Takeaway
Both routes work on ARM64: Ollama publishes an official multi-arch container image and an ARM64 Linux tarball with a documented systemd unit. For a single small household server, a native install (uv for the Python app, systemd for the app and Ollama) is lighter than Docker Compose; Compose is the tidier option for people who already run Docker. SQLite in WAL mode with one Uvicorn worker is ample; back up with the online backup API, never a plain file copy. Passkeys are impractical on a LAN, so a shared household PIN with a signed cookie is the realistic baseline.

### Cited Findings

**Ollama**
- Container: `docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama` for CPU only. The `latest` tag (updated 27 Nov 2026) has `linux/amd64` (about 3.4 GB compressed) and `linux/arm64` (about 2.5 GB compressed) images. — [Ollama Docker docs](https://docs.ollama.com/docker), [Docker Hub tags](https://hub.docker.com/r/ollama/ollama/tags)
- Native Linux: `curl -fsSL https://ollama.com/install.sh | sh`, or the ARM64 package `ollama-linux-arm64.tar.zst`; the docs give a systemd unit (`ExecStart=/usr/bin/ollama serve`, `User=ollama`, `Restart=always`) and `systemctl edit ollama` for environment overrides. — [Ollama Linux docs](https://docs.ollama.com/linux)
- "Ollama binds 127.0.0.1 port 11434 by default"; `OLLAMA_HOST` changes it. "By default models are kept in memory for 5 minutes before being unloaded" (`OLLAMA_KEEP_ALIVE`). `OLLAMA_MAX_LOADED_MODELS` defaults to 3 for CPU inference; `OLLAMA_NUM_PARALLEL` defaults to 1 on non-MLX backends. — [Ollama FAQ](https://docs.ollama.com/faq)
- Local-only mode: "Ollama can run in local only mode by disabling Ollama's cloud features" with `"disable_ollama_cloud": true` in `~/.ollama/server.json` or `OLLAMA_NO_CLOUD=1`. "Ollama pulls models from the Internet", so model download needs a connection once. — [Ollama FAQ](https://docs.ollama.com/faq)
- Licence MIT; latest release v0.40.20 (28 Nov 2026). — [LICENSE](https://github.com/ollama/ollama/blob/HEAD/LICENSE), [releases](https://github.com/ollama/ollama/releases)

**Python packaging and serving**
- uv is "An extremely fast Python package and project manager, written in Rust", with a universal lockfile, that "Installs and manages Python versions"; licensed "under either of Apache License, Version 2.0 or MIT license"; version 0.13.10 (24 Nov 2026). — [uv docs](https://docs.astral.sh/uv/), [uv README](https://github.com/astral-sh/uv#license)
- uv with FastAPI: `uv add fastapi --extra standard`, `uv run fastapi dev`; `uv run` resolves and locks automatically. uv publishes container images such as `ghcr.io/astral-sh/uv:debian-slim` and Python-tagged variants. — [uv FastAPI guide](https://docs.astral.sh/uv/guides/integration/fastapi/), [uv Docker guide](https://docs.astral.sh/uv/guides/integration/docker/)
- FastAPI: "use `fastapi run` to serve your FastAPI application"; it starts Uvicorn on `0.0.0.0:8000`. The container guide builds from the official Python image and names "When running on a Raspberry Pi" as a use case. For HTTPS it recommends a TLS termination proxy such as Traefik, Caddy or Nginx. — [FastAPI: run a server manually](https://fastapi.tiangolo.com/deployment/manually/), [FastAPI in containers](https://fastapi.tiangolo.com/deployment/docker/), [FastAPI: about HTTPS](https://fastapi.tiangolo.com/deployment/https/)
- Uvicorn can terminate TLS itself with `--ssl-keyfile` and `--ssl-certfile`; `--workers` defaults to 1. — [Uvicorn settings](https://github.com/Kludex/uvicorn/blob/main/docs/settings.md)
- Licences: FastAPI MIT (0.165.0, 18 Nov 2026); Uvicorn BSD-3-Clause; Starlette BSD-3-Clause. — [FastAPI](https://github.com/fastapi/fastapi/blob/HEAD/LICENSE), [Uvicorn](https://github.com/Kludex/uvicorn/blob/HEAD/LICENSE.md), [Starlette](https://github.com/Kludex/starlette/blob/HEAD/LICENSE.md)

**Docker on a Raspberry Pi**
- For 64-bit Raspberry Pi OS use Docker's Debian arm64 packages; "Docker Engine v28 will be the last major version to support Raspberry Pi OS 32-bit (armhf)". Debian Trixie 13 and Bookworm 12 are supported on arm64. — [Docker: Raspberry Pi OS](https://docs.docker.com/engine/install/raspberry-pi-os/), [Docker: Debian](https://docs.docker.com/engine/install/debian/)
- Docker Engine (Moby) and Docker Compose are Apache-2.0. — [moby LICENSE](https://github.com/moby/moby/blob/HEAD/LICENSE), [compose LICENSE](https://github.com/docker/compose/blob/HEAD/LICENSE)

**Raspberry Pi 5**
- Hardware: quad-core Cortex-A76 at 2.4 GHz; LPDDR4X in 1, 2, 4, 8 and 16 GB variants; "PCIe 2.0 x1 interface for fast peripherals (requires separate M.2 HAT or other adapter)"; "5V/5A DC power via USB-C, with Power Delivery support"; real-time clock powered from an external battery; microSD slot. — [Raspberry Pi 5 product page](https://www.raspberrypi.com/products/raspberry-pi-5/)
- Thermal: Arm cores are "progressively throttled back" between 80 and 85 degrees C; the fan starts at 50 degrees C. — [Raspberry Pi documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html)
- Price: the 16 GB board rose by $80 to $385 on 2 Nov 2026, attributed to "a lack of alternative supply for 16GB DRAM" after "steep rises in the cost of memory". — [Raspberry Pi news, 2 Nov 2026](https://www.raspberrypi.com/news/price-rises-for-some-16gb-raspberry-pi-products/)
- Conflict on the 8 GB price (both figures come from search-result summaries, the articles were not opened): Tom's Hardware lists $130 for October 2026, TechRadar and BGR report $175. — [Tom's Hardware](https://www.tomshardware.com/raspberry-pi/component-shortages-drive-raspberry-pi-prices-up-by-up-to-23-percent-escalating-lpddr4-lpddr5-costs-trigger-the-third-price-hike-of-the-year); [TechRadar](https://www.techradar.com/pro/raspberry-pi-5-price-hike-means-the-16gb-model-now-costs-three-times-what-it-did-at-launch-and-of-course-the-global-ram-shortage-is-to-blame)

**SQLite for a small multi-user app**
- WAL "provides more concurrency as readers do not block writers"; "All processes using a database must be on the same host computer; WAL does not work over a network filesystem"; `PRAGMA journal_mode=WAL` "is persistent"; an automatic checkpoint runs when the WAL reaches 1000 pages. — [SQLite WAL](https://sqlite.org/wal.html)
- "WAL mode is safe from corruption with synchronous=NORMAL ... but WAL mode does lose durability"; FULL "is atomic, consistent, isolated, and durable (ACID) in WAL mode". "The default setting for foreign key enforcement is OFF." `PRAGMA busy_timeout = milliseconds` sets the lock wait. — [SQLite PRAGMA](https://sqlite.org/pragma.html)
- Backups: copying the file of a database in mid-transaction can produce a corrupt copy; the Online Backup API copies a live database to a consistent snapshot, the CLI offers `.backup ?DB? FILE`, and `VACUUM INTO` writes "a consistent snapshot". — [How to corrupt an SQLite database](https://sqlite.org/howtocorrupt.html), [SQLite backup API](https://sqlite.org/backup.html), [SQLite CLI](https://sqlite.org/cli.html), [VACUUM](https://sqlite.org/lang_vacuum.html)
- Python: `Connection.backup(target, ...)` "Works even if the database is being accessed by other clients"; `sqlite3.connect()` defaults to `check_same_thread=True` and a 5-second timeout. — [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
- Flash storage: "in some flash memory controllers the wear-leveling logic can cause random filesystem damage if power is interrupted during a write." — [How to corrupt an SQLite database](https://sqlite.org/howtocorrupt.html)
- SQLite is in the public domain. — [SQLite copyright](https://sqlite.org/copyright.html)

**Migrations and replication**
- Alembic batch mode exists because SQLite "has almost no support for the ALTER statement"; it uses a "move and copy" workflow through `op.batch_alter_table()`, and autogenerate needs `render_as_batch=True` in `env.py`. Alembic is MIT (1.20.1, 22 Oct 2026); SQLAlchemy is MIT. — [Alembic batch migrations](https://alembic.sqlalchemy.org/en/latest/batch.html), [Alembic LICENSE](https://github.com/sqlalchemy/alembic/blob/HEAD/LICENSE), [SQLAlchemy LICENSE](https://github.com/sqlalchemy/sqlalchemy/blob/HEAD/LICENSE)
- Litestream "is a streaming replication tool for SQLite databases" that works "by effectively taking over the checkpointing process"; each database replicates to a single destination; replica types include a plain file path, S3-compatible storage, SFTP and NATS. Apache-2.0; v0.5.18 (3 Nov 2026). — [Litestream: how it works](https://litestream.io/how-it-works/), [Litestream config reference](https://litestream.io/reference/config/), [LICENSE](https://github.com/benbjohnson/litestream/blob/HEAD/LICENSE)

**Household authentication**
- Passkeys need a secure context and a domain name, not an IP address (section 1). — [W3C WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/)
- A cookie marked `Secure` "is sent to the server only when a request is made with the `https:` scheme (except on localhost)". — [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)
- Licences for the pieces a PIN login needs: argon2-cffi MIT, itsdangerous BSD-3-Clause, py_webauthn BSD-3-Clause, aiosqlite MIT. — [argon2-cffi](https://github.com/hynek/argon2-cffi/blob/HEAD/LICENSE), [itsdangerous](https://github.com/pallets/itsdangerous/blob/HEAD/LICENSE.txt), [py_webauthn](https://github.com/duo-labs/py_webauthn/blob/HEAD/LICENSE), [aiosqlite](https://github.com/omnilib/aiosqlite/blob/HEAD/LICENSE)

### Inferences
- Docker Compose versus systemd: Compose gives one file and identical behaviour on laptop and Pi, but it adds the Docker daemon and a 2.5 GB Ollama image pull, which is slow on household broadband and heavy for an SD card. Native install (uv-managed Python, two systemd units) uses less disk and RAM and lets Ollama use its documented service. Offer the native path as the default on the Pi and Compose as the alternative.
- Bind Ollama to loopback (the default) and let only the FastAPI app talk to it; exposing port 11434 on the LAN gives every device unauthenticated model access. Set `OLLAMA_NO_CLOUD=1` to match the no-cloud requirement, and lower `OLLAMA_MAX_LOADED_MODELS` to 1 and shorten keep-alive on 8 GB machines so the model does not sit in memory next to the app.
- On the Pi, put the database and photos on an SSD (USB or the M.2 HAT) with the 5 V / 5 A supply, because SQLite's own documentation blames flash controllers and power loss for corruption; treat the SD card as boot-only where possible.
- SQLite settings per connection: `journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout` of about 5000 ms, and `synchronous=FULL` (the write volume of a household is tiny, so durability is cheap; NORMAL is acceptable if the loss of the last write on power cut is tolerable). Run a single Uvicorn worker so there is one writer process.
- Never keep the database on a network share or a synced folder (WAL needs shared memory on one host), and never back it up with a file copy while the app runs. A nightly `Connection.backup()` or `VACUUM INTO` to a second disk, plus a copy of the photo directory, is enough; Litestream's file replica is an optional upgrade, and its cloud replicas would break the local-only rule.
- With `render_as_batch=True`, Alembic migrations can run automatically at start-up, which suits unattended home upgrades; take a backup snapshot first.
- Authentication: a household PIN (hashed with Argon2, rate-limited) that issues a long-lived signed, `HttpOnly`, `SameSite=Lax` cookie per device, with a named profile per family member chosen once. Add `Secure` only when served over HTTPS. Over plain HTTP, anyone on the Wi-Fi can read the PIN and cookie, so the PIN is a courtesy lock against guests, not real security. Passkeys make sense only as a later option for HTTPS deployments that use a DNS name.
- At the November 2026 price ($385 for 16 GB), a Raspberry Pi 5 is no longer the cheap choice; an existing laptop is the economical default host and the Pi 5 8 GB the dedicated-device option.

### Gaps
- Windows and macOS laptop deployment (service management, Docker Desktop licensing, WAL on virtualised bind mounts) was not researched.
- The current 8 GB Raspberry Pi 5 price is UNVERIFIED because sources conflict; the official product page still showed the old 16 GB price ($305) on the day of the fetch.
- NVMe boot specifics and the recommended power supply wording were not captured from the long documentation page.
- Ollama's memory needs per model size and Pi 5 inference speed were out of scope here.
- uv's corporate ownership and long-term governance were not checked.
- Litestream on ARM64 and its behaviour alongside Alembic batch migrations were not verified.

## 8. Ranked recommendation

### Takeaway
Ship two modes on a stable hostname: a zero-setup HTTP basic mode that always works, and an HTTPS full mode backed by a per-household local certificate authority with a guided "trust this home server" step for each phone. That is the only combination that is free, offline, account-free and gives a secure context on both Chrome for Android and Safari on iOS. Offer Tailscale or a public DNS name with Let's Encrypt as opt-in shortcuts for households with internet and one confident person.

### Inferences

**Best default**
1. Transport: HTTP basic mode plus local-CA HTTPS (Caddy `tls internal`, Apache-2.0, or an app-generated CA using `cryptography` served by Uvicorn). No redirect from HTTP to HTTPS and no HSTS. An onboarding page on the HTTP side offers the root certificate and per-platform steps, and warns honestly about the Android dialog. Use a `.local` name with a DHCP reservation so the origin never changes.
2. App: manifest with `id`, `start_url`, 192 and 512 px icons and `display: standalone`; a small hand-written service worker for the shell; idb (ISC) for the read-only inventory copy and the write outbox; an explicit server-reachability probe driving sync, with Background Sync only as a Chromium bonus.
3. Capture: `getUserMedia` for live QR scanning and `MediaRecorder` for voice notes in full mode; file-input capture and still-image QR decoding everywhere; client-side resize to JPEG before upload; a JS QR decoder (MIT barcode-detector polyfill) where BarcodeDetector is missing.
4. Reminders: in-app "expiring soon" list and count as the built-in mechanism; an optional notifier URL (Apprise, BSD-2-Clause) so households can point at a self-hosted ntfy (Apache-2.0 option) or Gotify (MIT); Web Push only as an explicit opt-in that states it uses Google, Mozilla or Apple push servers.
5. Frontend: vanilla JS with web components, optionally a vendored Lit (BSD-3-Clause) or Preact plus htm (MIT, Apache-2.0) bundle; a small own stylesheet or a frozen copy of Pico 2.1.1.
6. Server: uv-managed Python, one Uvicorn worker, SQLite in WAL with foreign keys on, Alembic batch migrations, nightly online backup; Ollama as a loopback-only systemd service with cloud features disabled. Provide a Compose file as the alternative install.
7. Access: household PIN with a signed device cookie.

**Fallback when the household cannot set up HTTPS**
- Stay in HTTP basic mode and say so in the UI: photos through the file-input camera, QR by photographing the label, voice notes where the phone offers a recorder (otherwise typed notes), reminders inside the app only, use on home Wi-Fi only, and a home-screen shortcut instead of an installed app. Everything else (browse, search, add, edit) works the same.

**What to avoid, and why**
- Self-signed leaf certificates: every phone sees a warning, and Chromium refuses to register the service worker when the certificate has an error, so the main reason for HTTPS (offline) still fails.
- Trusted Web Activity: it requires publicly verifiable HTTPS and asset links, which a LAN-only server cannot provide.
- Shipping one shared certificate and private key for a public wildcard name: Let's Encrypt calls this a key compromise that leads to revocation and puts users at risk.
- The Chrome insecure-origin flag as a product path: it is a developer testing aid, Chrome-only, and can disappear.
- Depending on Web Push or Background Sync as the only mechanism: the first needs vendor cloud services and internet, the second exists only in Chromium and does not know whether the home server is reachable.
- A public HTTPS page that calls the home server through Chrome's Local Network Access permission: hosted dependency, Chrome-only, extra prompt.
- GPL and stale components in the bundle: `pillow-heif` binary wheels (GPLv2), acme.sh (GPL-3.0), the discontinued `pi-heif`, html5-qrcode (no release since 2023); mkcert as a shipped runtime component (development tool, last release 2022).
- Keeping the SQLite file on a network share or backing it up with a plain copy, and exposing Ollama's port on the LAN.
- Buying a 16 GB Raspberry Pi 5 just for this at the current $385 price when a spare laptop will do.

### Gaps
- The recommendation rests on documentation and source reading. Before it is fixed in a requirements document, four things need a test on real phones: file-input photo and audio capture over HTTP; installing and trusting a local root on a current Android phone and an iPhone, then registering a service worker; `.local` resolution on the household's actual router; and what iOS Safari 27 uploads for a HEIC photo.
