# Definition of done: native phone app

## Possible in the cloud
- **Web app first** (`kits/look`, `method/clicksteps/hosting-account.md`): installable from the phone browser, deployed, opened on his phone. Default route.
- **Expo / React Native** code, tests and web preview (`npx expo export --platform web`) deployed to a URL he opens on the phone.
- Expo cloud builds (EAS) only if he has an Expo account; the account and token are his steps.

## Needs his accounts (NEEDS_YOU click steps)
- **iPhone, no Mac needed:** Expo builds the app and sends it to TestFlight from the cloud. Read https://docs.expo.dev/submit/ios/ first, the steps change.
  - From him: an Apple Developer account (paid, his yes), an Expo account with a token, and an App Store Connect API key, a team key because only that can manage the certificates. Token and key go through the secure form.
  - The first `eas build -p ios` runs with its questions, because it sets up what is missing. Later ones run without.
  - `eas submit -p ios` without questions needs the app to exist in App Store Connect and its number as `ascAppId` in `eas.json`.
  - His taps: Apple's agreements, the store page, Submit for Review.
  - Only native code outside Expo needs Xcode on his Mac.
- Android Play Store upload: Play Console account (paid, his yes).

Done means: web app or web preview live and checked on his phone; native store steps listed in `NEEDS_YOU.md` with what each should show.
