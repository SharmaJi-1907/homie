---
paths:
  - "app/src/main/**"
---

# UI rules

The main user is a non-technical mother who speaks Hindi and Hinglish. Read the UX section of `docs/PRD.md` before changing a screen.

## Shape of the app

- Home is two big halves: "रख दिया / Rakh diya" and "कहाँ है? / Kahan hai?". Do not add a third main button. Other things go behind Settings, which is for the owner.
- The button decides the intent. Never guess whether she is putting away or asking.
- Confirm before save. Show one confirm card (photo, item, place), read it aloud once, with "हाँ, ठीक है" and "नहीं". Nothing is written to the database before "हाँ". When unsure, show up to three photo tiles. Keep a 10-second undo.
- Answers always show the photo, the full place and the age ("3 din pehle"), with one-tap "मिल गया" and "यहाँ नहीं है".

## Text and language

- Every user-visible string is in `res/values*/strings.xml`. No literal strings in Kotlin or Compose code.
- Hindi is the default. Hinglish and English are selectable, one language at a time.
- Avoid gendered first-person verbs ("मैं गया", "मैंने की"). Use forms that work for any speaker, such as "रख दिया गया" or a noun form.
- Keep sentences short. Show plain words, never error codes or stack traces.

## Size and touch

- Main buttons are at least 72 dp tall. Other touch targets are at least 48 dp.
- Text is in `sp`, never `dp` or `px`. Do not fix the height of anything that holds text.
- Test every changed screen at the largest system font size and at phone width, and say so in the change.
- Colour is never the only signal. Keep contrast high.

## Voice failures

- Every voice step has a typed fallback. If recognition is unavailable, empty, slow or wrong, show "Phir se boliye" and "Likh kar batao" with the keyboard one tap away.
- Voice is push-to-talk and foreground only. Show a big mic, play a beep and show live text.
- Text is always on screen when something is read aloud.
- Hide features that need a missing capability (for example no local Hindi voice). Do not show a broken button.

## Network

- A screen that can use the network says so in plain words and is off until she or the owner switches it on.
