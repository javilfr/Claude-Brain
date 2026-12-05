# What only you can do to put the site online

The site in `site/` is ready and checked. It is NOT online yet. These steps are yours:

1. Open https://pages.cloudflare.com on your phone and tap "Sign up" (or "Log in" if you have an account).
2. Tap "Create a project", choose "Upload assets", name it `pawswalks` and tap "Create".
3. Tap "Select from computer" (on a phone: "Choose files"), pick the files inside the `site` folder, then tap "Deploy site".
4. Open the project, tap "Custom domains", tap "Set up a custom domain" and type `pawswalks.example`.
5. Tap "Continue". If your domain is not at Cloudflare it shows a DNS record to add: log in to the company where you bought `pawswalks.example`, open its DNS settings, tap "Add record", choose type CNAME, name `@` (or `www`), and paste the value shown.
6. Wait a few minutes to a few hours, then open https://pawswalks.example to see it.
