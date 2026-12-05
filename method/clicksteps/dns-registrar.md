# Point a domain at the app (DNS at the registrar)

**Why:** only he can log in to the registrar.

Records to add (from the host, e.g. Vercel domain settings): `<type A/CNAME> <name> <value>`.

**Clicks (generic):** log in to the registrar > your domains > `<domain>` > DNS / DNS records > Add record > type, name, value > Save.
- **Namecheap:** Domain List > Manage > Advanced DNS > Add New Record.
- **GoDaddy:** My Products > Domains > `<domain>` > DNS > Add New Record.
- **Cloudflare:** select the site > DNS > Records > Add record; set proxy to "DNS only" (grey cloud) unless told otherwise.

**Check:** wait up to an hour; I run `dig +short <domain>` and open `https://<domain>`; the host shows the domain as valid.
