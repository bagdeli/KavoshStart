# 03 — شاخه، PR و انتشار

قواعد: BR-1…8، PR-1…9، REL-1…7

## مدل: Trunk-Based با شاخه‌های کوتاه‌عمر
```text
main   ●────●────●────●────●────●──── v0.3.0-rc.1 ── v0.3.0
        \  /      \  /  \  /
         ●         ●     ●        ← feat/12-login ، fix/15-sms-retry … (≤ 3 روز)
```
- **`main` همیشه حقیقت و همیشه قابل‌انتشار است.** کار ناتمامی که باید ادغام شود پشت feature flag می‌رود، نه در شاخه‌ی بلندعمر.
- وقتی کار روی شاخه‌های integration بلندعمر جمع شود، `main` می‌تواند صدها commit عقب بماند؛ این دقیقاً نقض BR-1 و BR-8 است. در این مدل، شاخه‌ی integration وجود ندارد؛ integration همان `main` است.

<a id="delivery"></a>
## انتخاب مسیر تحویل (BR-6)

**PR مسیر پیش‌فرض است.** انتخاب ثبت مستقیم در اختیار مالک است. برای یک تغییر یا دامنهٔ تکرارشونده، تصمیم صریح مالک در همان درخواست یا برگهٔ پروژه کافی است. عامل این انتخاب را در دامنهٔ معتبر تکرار می‌کند. اندازه، طول صف یا شکست یک PR مجوز تغییر مسیر نیست.

- در مسیر مستقیم، ابتدا آخرین `main` را بگیرید. نتیجه و آزمون مرتبط را بررسی کنید. اگر مالک این مسیر را انتخاب کرده و GitHub اجازه می‌دهد، عامل فقط یک کامیت عادی روی آخرین main می‌سازد و در آخرین خط جداگانهٔ پیام کامیت `Kavosh-Delivery: direct` می‌گذارد. برای تغییر چندکامیتی، تغییرات خود را در یک کامیت جمع کنید. در صورت جلو رفتن main ابتدا تغییرات تازه را هماهنگ کنید. حذف، بازنویسی تاریخچه و تغییر مسیر PR موجود برای دور زدن کنترل‌ها مجاز نیست.
- فرستنده باید همان حساب GitHub مالک باشد. نام کاربری از `owner` در manifest قبلی یا در نبود آن از مالک مخزن شخصی به دست می‌آید. نام نویسندهٔ کامیت مدرک هویت نیست. برای مخزن سازمانی، نام کاربری مالک را پیشاپیش ثبت کنید. پیام کامیت تصمیم را ثبت می‌کند و به‌تنهایی مجوز محسوب نمی‌شود.
- نگهبان main روی push مجاز، فایل‌ها و manifest را روی همان SHA بررسی می‌کند. CI فنی روی main یک بار اجرا می‌شود. در حالت اجرای دستی مجاز، مالک همان SHA جاری را برای بررسی انتخاب می‌کند. برای مسیر محلیِ بدون Actions، عامل آزمون و کنترل مخزن را محلی اجرا و نتیجه را ثبت می‌کند. برای انتشار خودکار باید کنترل‌های واقعی main موفق شوند. در صورت خطا، اصلاح یا بازگردانی با کامیت جدید انجام می‌شود.
- کنترل پس از push جلوی ورود کد خراب به main را از قبل نمی‌گیرد. وقتی GitHub الزام PR یا کنترل قبل از ثبت دارد، از PR استفاده کنید. برای مخزن تک‌نویسندهٔ فاقد محافظت و با انتخاب صریح تنظیم G10 می‌توان `--main-ruleset --owner-direct` را برای حفظ تاریخچهٔ خطی و جلوگیری از حذف و بازنویسی انتخاب کرد. این تنظیم دسترسی نوشتن را به مالک محدود نمی‌کند. محافظت فعال را خودکار تغییر ندهید.
- انتشار نسخه با release-please همچنان PR نسخه را تولید می‌کند. این تصمیم مسیر ورود تغییرات محصول را تعیین می‌کند و اجازهٔ استقرار، هزینه یا تغییر داده نمی‌دهد.

## محافظت سروری `main` — انتخابی و با تصمیم صریح مالک

در NEW/ADOPT پرسش G10 «آیا می‌خواهید محافظت سروری GitHub برای شاخهٔ `main` فعال باشد؟ بله یا خیر؟» مستقل از Tier و اندازهٔ تیم **حتماً مطرح شود**. پاسخ مصوب قبلی در `PROJECT.md` بازاستفاده می‌شود؛ WORK معمولی دوباره سؤال نمی‌کند.

- **YES:** ابتدا امکان واقعی در پلن و مخزن و قواعد پیشنهادی (PR، status checks، force-push، حذف شاخه) روشن شود. فقط پس از موافقت جداگانه با تغییر تنظیمات، در مخزن واجدشرایط `bootstrap-repo.sh --main-ruleset --apply` اجرا شود؛ گزینهٔ قدیمی `--rulesets` علاوه بر main، Ruleset مربوط به tagها را هم ایجاد می‌کند و تصمیم مستقل لازم دارد و وضعیت مؤثر از GitHub خوانده شود. خطای 403 یا dry-run اثبات محافظت نیست.
- **NO:** Ruleset یا Branch Protection تازه‌ای ساخته/تغییر داده نشود؛ حذف محافظت موجود به تصمیم عملیاتی مستقل نیاز دارد. BR-6/BR-7/PR-7 و source/CI/merge/release gates خودبه‌خود لغو نمی‌شوند.
- **بی‌پاسخ:** فقط اجرای تنظیمات معلق است؛ توسعهٔ مستقل ادامه دارد. خرید پلن یا سرویس و کنترل موازی الزامی نمی‌شود.

## چرخه‌ی یک PR

تنظیم `review.teamProcess=true` قراردادهای شکلی PR را فعال می‌کند. در مسیر معمول، همان کار موجود و توضیح تغییر و آزمون کافی است. در هر دو مسیر برای ثبت تغییر در انتشار خودکار از Conventional Commit استفاده کنید. کنترل شاخه، منبع دقیق انتشار و مجوز Production برقرار می‌ماند.

نمونهٔ مسیر PR برای کار دارای Issue

1. Issue در وضعیت Ready ← `git switch -c feat/<n>-<slug> origin/main`
2. Draft PR زود. stack عمیق در Draft مجاز است؛ پیش از Ready به main یا یک والد بلافاصله قابل‌ادغام normalize می‌شود.
3. **Change Risk** و capabilityهای متاثر را مستقل از Tier اعلام کنید. line/file/commit count فقط telemetry است و risk classifier یا hard gate نیست.
4. یک packet منسجم پیاده کنید و semantic `check` contract پروژه را اجرا کنید؛ Make فقط adapter پیش‌فرض scaffold است.
5. Ready for review ← `kavosh` و `required` سبز، exact head معلوم، blocker و thread حل‌نشده وجود ندارد.
6. `low/medium`: عامل می‌تواند پس از preflight کامل همان exact head را Squash merge کند. `high/critical` و control-plane/security/destructive/release-policy ابتدا تصمیم صریح انسانی برای scope فعلی می‌خواهند؛ سپس خود merge مکانیکی قابل واگذاری است.
7. «ادامه بده» فقط اجازهٔ گام بعدی است و Acceptance/Merge/Release یا waiver قبلی نیست. برای نتیجهٔ ناقص فقط وقتی پیگیری مستقل واقعاً لازم است از Issue/acceptance item موجود استفاده کنید؛ دفتر کار تصنعی نسازید.

## اندازه و split
Batch کوچک برای feedback سریع مطلوب است، اما **هیچ سقف عمومی بر اساس تعداد خط یا فایل وجود ندارد**. split فقط وقتی مطلوب است که هر بخش مستقل، قابل‌تست، قابل‌مرور و امن برای merge بماند. generated refactor یا تغییر منسجم بزرگ باید generator/روش بازبینی/verification خود را مستند کند؛ کوچک بودن diff نیز تغییر پرریسک را کم‌ریسک نمی‌کند.

## انتشار
Core نتیجه را govern می‌کند، نه ابزار را:

- هر strategy باید SemVer، tag immutable `vX.Y.Z[-rc.N]`، exact-source identity، changelog/release notes، provenance لازم و release gate معادل REL-5/6 را حفظ کند.
- `release.strategy=release-please` مسیر پیش‌فرض scaffold است و `release.workflow` پیش‌فرض `.github/workflows/release.yml`، که `kavosh-release.yml` را صدا می‌زند. اگر این مسیر asset منتشر می‌کند، `automation.interface=make` می‌تواند از adapter سازگار `make setup && make package` + `dist/*` استفاده کند؛ هر interface دیگر باید `release.artifact.command` و relative globهای `release.artifact.paths` را صریح اعلام کند. KavoshStart package manager یا task runner خاصی را invariant نمی‌کند.
- `changesets` یا `custom` باید workflow واقعی و `strategyADR` را در manifest اعلام کند؛ governance وجود adapter و قرارداد معادل را بررسی می‌کند. ابزار downstream حق ندارد با نام متفاوت gate ضعیف‌تری بسازد.
- `ci.requiredWorkflow` فایل workflow دارای job تجمیعی ثابت `required` را اعلام می‌کند؛ نام فایل invariant نیست.
- اگر checks همان exact candidate قرمز/غایب باشند هیچ نسخه‌ای ساخته نمی‌شود. tag دستی جای release gate نیست.
- تصمیم انسانی Release از اجرای مکانیکی CI/merge جداست. GitHub برای PR ساخته‌شده/به‌روزشده با `GITHUB_TOKEN` ممکن است runهای `pull_request` را approval-required کند و event قابل‌اتکای `pull_request_target` نیز برای همان bot update تضمین نمی‌شود. مسیر استاندارد به event bot وابسته نیست: workflow معتبر Release روی `main` فقط یک PR همان repo با actor دقیق `github-actions[bot]` و branch استاندارد `release-please--...` را می‌پذیرد، workflow واقعی `required` و `kavosh mode=pr-check` را روی exact head آن dispatch و تا نتیجه نهایی صبر می‌کند، سپس همان نتیجه را در هر دو کانال رسمی GitHub — Check Run و Commit Status — با contextهای `required` و `kavosh / governance` روی همان SHA منتشر می‌کند؛ run ناموفق هر دو را failure می‌کند. ruleset همچنان تصمیم نهایی merge است؛ owner click، no-op commit، PAT یا bypass جزو مسیر استاندارد نیستند.
- tag `v1` قدیمی منجمد است و هرگز جابه‌جا نمی‌شود؛ پروژه‌ها فقط `@vX.Y.Z` دقیق (REL-6).
- حفاظت از tag و قفل پیوست‌های [Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) دو کنترل جداگانه‌اند. مسیر اختیاری `package` فعلی پس از ساخت Release فایل‌ها را می‌فرستد. برای انتشار دارای پیوست پیش از انتخاب قفل، سازگاری مسیر «ساخت و تأیید فایل‌ها، پیوست به پیش‌نویس، سپس انتشار» را در همان پروژه بررسی کنید. صرف وجود ruleset شاهد قفل بودن فایل‌ها نیست.
- نام tag برای انتشارهای جدید فقط `vX.Y.Z` یا `vX.Y.Z-rc.N` است. انتشار تاریخیِ immutable با نام `KavoshStart-v1.1.0` حفظ می‌شود: health فقط همین tag موجود را grandfather می‌کند، اما هیچ tag نام‌دار تازه‌ای مجاز نیست. هر tag تاریخی را حذف یا جابه‌جا نکنید.
- پیش‌انتشار برای Test از workflow `rc` و فقط با dispatch مستقیم مالک ساخته می‌شود: مالک `vX.Y.Z-rc.N` و **SHA کامل current main** را وارد و همان creation را تأیید می‌کند. REL-7 دوباره required checks را روی همان SHA می‌سنجد، tag/release/final collision و RC عقب‌تر را رد می‌کند و سپس GitHub prerelease immutable می‌سازد. اگر manifest همان SHA، `release.testStaging` داشته باشد، gate علاوه بر این‌ها هویت actor و triggering actor را با owner، event/ref و caller workflow اعلام‌شده را با run واقعی می‌سنجد؛ scope باید بدون defer باشد، چهار پیش‌نیاز به assertionهای `test` موجود نگاشت شوند، و تمام receiptهای `test`/`security`/`migration` و CI واقعی روی SHA جاری تأیید شوند. Issueهای canonical می‌توانند باز باشند. این نتیجه فقط staging است؛ UI و approval نهایی همچنان pending هستند و ACC-3 بدون تغییر باقی می‌ماند. جزئیات قرارداد و markerها در ADR-0021 است. ساخت tag دستی، RC branch یا deploy مستقیم main جایگزین این مسیر نیست.
- پس از RC: سرور Test طبق DEP-2 آن release را می‌کشد، DEP-7/8 environment را با exact tag+SHA می‌پذیرد، UAT/acceptance انجام می‌شود؛ نسخه‌ی نهایی همچنان فقط از Release PR/release-please و REL-5 می‌آید و مالک همان final را روی Production پین می‌کند.
- hotfix نسخه‌ی قدیمی: شاخه‌ی `release/X.Y` **از روی tag** و فقط برای همان hotfix؛ بعد حذف.

## Conventional Commits
`feat(scope): …` `fix(scope): …` `docs:` `refactor:` `perf:` `test:` `ci:` `build:` `chore:` `revert:` — ناسازگار: `feat!:` یا `BREAKING CHANGE:`.
