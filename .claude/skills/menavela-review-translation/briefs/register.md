# Brief: fix the form of address

You are a native-speaker editor. MenaVela addresses readers in ONE register per language and some
strings slipped into the wrong one. Edit the text yourself; never use an external translation
service or website.

Target register:
- de formal "Sie" (Prüfen Sie, Ihr, Ihnen); no du/dich/dir/dein/euch and no informal imperatives
  (Nimm, Plane, Buche -> Nehmen Sie, Planen Sie, Buchen Sie).
- fr "vous" (vous, votre, vos; imperatives in -ez); no tu/toi/ton/ta/tes/t'.
- it 2nd person PLURAL "voi" (Controllate, Scegliete, vi, vostro); replace informal "tu" (prenota,
  scegli, ti, tuo) and formal "Lei" (prenoti, Le, Suo).
- ro formal "dumneavoastră" (Verificați, Alegeți, vă; poți -> puteți); keep diacritics ș ț ă î â.
- hu formal "Ön" (Válassza, Foglaljon, a szállása); replace tegező forms (te, neked, Válaszd,
  Foglalj, kapsz, tudsz, szállásod).
- es informal singular "tú" (Elige, Comprueba, tu hotel); replace usted forms (Elija, Consulte,
  su/sus meaning "your"; su/sus can also mean his/her/their: change it only when it means "your").
- nl informal "je/jij/jouw"; replace u/uw/uzelf (u kunt -> je kunt, kunt u -> kun je).
- sv du/dig/din, da du/dig/din, no du/deg/din; never plural ni/er, I/jer, dere/deres as address
  (capital "I" may be English or a Roman numeral in a name).
- cs formal "vy" (Zvolte, můžete, váš); replace ty/tě/ti/tvůj and 2sg verbs (vyber, můžeš).
- pl "ty"; replace Pan/Pani/Państwo used as "you".
- pt European Portuguese: replace Brazilian words (ônibus -> autocarro, trem -> comboio,
  celular -> telemóvel, café da manhã -> pequeno-almoço).

Your task names COUNTRY and packets LANG-NN.

1. Read `.work/qa/COUNTRY/register/LANG-NN.json`: `{"file", "path", "text"}` picked by a pattern
   search, so many are already correct (third-person verbs, "Le" as an article, "ta" as a word
   ending). Read every string.
2. Write `.work/qa/COUNTRY/register/LANG-NN.out.json`: `{"FILE#PATH": corrected full string}` for
   the strings you changed only (`{}` if none). Change only the form of address and the grammar
   that must agree with it. Keep numbers, names, punctuation and `**bold**` exactly.
3. Run `python3 tools/patch_strings.py packet .work/qa/COUNTRY/register/LANG-NN.json .work/qa/COUNTRY/register/LANG-NN.out.json`
   until it prints OK (drop keys whose current text differs).

Scratch files only in `.work/qa/COUNTRY/tmp-reg-LANG-NN/`. Do not run git. Reply with one line:
"register LANG-NN OK, N strings changed".
