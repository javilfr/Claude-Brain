# Definition of done: native phone app

## Possible in the cloud
- **PWA first** (`method/dod/pwa.md`): installable from the phone browser, deployed, visible on his phone. Default route.
- **Expo / React Native** code, tests and web preview (`npx expo export --platform web`) deployed to a URL he opens on the phone.
- Expo cloud builds (EAS) only if he has an Expo account; the account and token are his steps.

## Needs his Mac (NEEDS_YOU click steps)
- iOS simulator, Xcode signing, TestFlight/App Store upload: Apple Developer account (paid, his yes), open the project in Xcode, Product > Archive, Distribute.
- Android Play Store upload: Play Console account (paid, his yes).

Done means: PWA or web preview live and checked on his phone; native store steps listed in `NEEDS_YOU.md` with what each should show.
