# Changelog

## [11.2.0](https://github.com/bagdeli/KavoshStart/compare/v11.1.0...v11.2.0) (2026-12-23)


### Features

* **security:** ask for role-specific MFA choices and require QR for TOTP setup ([#242](https://github.com/bagdeli/KavoshStart/issues/242)) ([a5caa68](https://github.com/bagdeli/KavoshStart/commit/a5caa686e1b0b7c7316b2a8979c85863f7147d76))

## [11.1.0](https://github.com/bagdeli/KavoshStart/compare/v11.0.0...v11.1.0) (2026-12-22)


### Features

* **intake:** prefer SQL Server and capture the owner edition and release choice ([#240](https://github.com/bagdeli/KavoshStart/issues/240)) ([40f3851](https://github.com/bagdeli/KavoshStart/commit/40f3851c860526750180ed4f77c0da8f17710192))


### Bug Fixes

* **deps:** bump googleapis/release-please-action from 5.0.1 to 5.0.3 in the actions-minor-patch group ([#238](https://github.com/bagdeli/KavoshStart/issues/238)) ([b500f7a](https://github.com/bagdeli/KavoshStart/commit/b500f7a5a80ae6b2baf70957968e62d097545c44))

## [11.0.0](https://github.com/bagdeli/KavoshStart/compare/v10.1.0...v11.0.0) (2026-12-12)


### ⚠ BREAKING CHANGES

* v11 uses owner closure and source-bound checks for tracked acceptance. PRs remain the default. Owners can select direct delivery under BR-6 where branch settings permit it. Refresh hooks, agent instructions, manifest and caller pins together. See docs/migrations/direct-upgrade-compatibility.md.

### Features

* support owner-directed delivery and verify scoped Actions results ([#236](https://github.com/bagdeli/KavoshStart/issues/236)) ([4fddf44](https://github.com/bagdeli/KavoshStart/commit/4fddf44e4fb1316d629c579dc2b2ee840c72ba56))

## [10.1.0](https://github.com/bagdeli/KavoshStart/compare/v10.0.0...v10.1.0) (2026-12-12)


### Features

* **security:** default local web login to ASP.NET Core Identity and scope MFA by risk ([#234](https://github.com/bagdeli/KavoshStart/issues/234)) ([2a8c642](https://github.com/bagdeli/KavoshStart/commit/2a8c642c61c2e77cea62476cbb44830aa082728c))

## [10.0.0](https://github.com/bagdeli/KavoshStart/compare/v9.1.3...v10.0.0) (2026-12-12)


### ⚠ BREAKING CHANGES

* v10 delegates routine delivery to agents at all sizes. The owner makes sensitive decisions. See docs/migrations/direct-upgrade-compatibility.md.
* NEW requires a supported .NET-first decision or a reviewed management exception before scaffolding. Existing ADOPT and UPGRADE stacks remain unchanged. See docs/migrations/direct-upgrade-compatibility.md and intake/STACK-DECISION.md. Synthetic .NET SDK 10.0.404 build and manifest/caller integration test passed.

### Features

* prefer .NET for new projects and require approved alternatives ([#228](https://github.com/bagdeli/KavoshStart/issues/228)) ([b69dc97](https://github.com/bagdeli/KavoshStart/commit/b69dc97a646a26ac3a6348843b7d9c3a5eccfaa7))
* delegate routine delivery across all tiers ([#233](https://github.com/bagdeli/KavoshStart/issues/233)) ([83add6f](https://github.com/bagdeli/KavoshStart/commit/83add6fa1e7535afa5a3e6229de410b8d258d527))


### Bug Fixes

* align intake validation, release health and capability history ([#231](https://github.com/bagdeli/KavoshStart/issues/231)) ([430ed21](https://github.com/bagdeli/KavoshStart/commit/430ed21252062589d8c1b0006df85f8799314989))
* **ci:** synchronize named action pins and update Node and release tooling ([#227](https://github.com/bagdeli/KavoshStart/issues/227)) ([2f9cb3e](https://github.com/bagdeli/KavoshStart/commit/2f9cb3ecbb0fdf6ed4bbc03edc32dfa3daf16a3e))

## [9.1.3](https://github.com/bagdeli/KavoshStart/compare/v9.1.2...v9.1.3) (2026-11-28)


### Bug Fixes

* **docs:** align agent guidance and optional planning with published rules ([#225](https://github.com/bagdeli/KavoshStart/issues/225)) ([a64f987](https://github.com/bagdeli/KavoshStart/commit/a64f987bb55571d4d0ff9fee079703f30b83683b))

## [9.1.2](https://github.com/bagdeli/KavoshStart/compare/v9.1.1...v9.1.2) (2026-11-27)


### Bug Fixes

* **ci:** retry finalized artifact archive HTTP 404 in live smoke check ([#224](https://github.com/bagdeli/KavoshStart/issues/224)) ([485bd73](https://github.com/bagdeli/KavoshStart/commit/485bd738a4e40d517976c19ca141349d118a22a5))
* **docs:** align intake and historical decisions with published contracts ([#222](https://github.com/bagdeli/KavoshStart/issues/222)) ([4f3e3e7](https://github.com/bagdeli/KavoshStart/commit/4f3e3e757293583219162441c57e95f262abff16))

## [9.1.1](https://github.com/bagdeli/KavoshStart/compare/v9.1.0...v9.1.1) (2026-11-13)


### Bug Fixes

* **ci:** bound newly-uploaded artifact metadata 404 retries ([#216](https://github.com/bagdeli/KavoshStart/issues/216)) ([e0c9ad4](https://github.com/bagdeli/KavoshStart/commit/e0c9ad479bed77afc4246bdb607f433bb6c5ec5a))
* **ci:** classify artifact readback failures without weakening evidence gates ([#215](https://github.com/bagdeli/KavoshStart/issues/215)) ([a7d1272](https://github.com/bagdeli/KavoshStart/commit/a7d12722b859778b40525e1073d8eca436235641))
* **staging:** render exact opt-in REL-7 caller without changing legacy RC ([#214](https://github.com/bagdeli/KavoshStart/issues/214)) ([56649e0](https://github.com/bagdeli/KavoshStart/commit/56649e0199e1f5a534fe444d47edc7c526470481))

## [9.1.0](https://github.com/bagdeli/KavoshStart/compare/v9.0.1...v9.1.0) (2026-11-13)


### Features

* **intake:** opt-in verified GitHub main protection with no tag changes ([#210](https://github.com/bagdeli/KavoshStart/issues/210)) ([#211](https://github.com/bagdeli/KavoshStart/issues/211)) ([6d68f2e](https://github.com/bagdeli/KavoshStart/commit/6d68f2e23e746d3f8c06c889e9944f16e6387168))

## [9.0.1](https://github.com/bagdeli/KavoshStart/compare/v9.0.0...v9.0.1) (2026-10-25)


### Bug Fixes

* **ci:** avoid duplicate core runs in T2 heavy pipeline ([#199](https://github.com/bagdeli/KavoshStart/issues/199)) ([cf58fe0](https://github.com/bagdeli/KavoshStart/commit/cf58fe007dc1d944add54ea011110067ad292d20))

## [9.0.0](https://github.com/bagdeli/KavoshStart/compare/v8.1.0...v9.0.0) (2026-10-24)


### ⚠ BREAKING CHANGES

* **governance:** Owner-operated projects use a scoped, tested fast path; formal team process is opt-in via review.teamProcess. Preserve required source CI, sensitive-risk enforcement, immutable releases and real authority boundaries.

### Features

* **governance:** balance owner-led quality and delivery speed ([#197](https://github.com/bagdeli/KavoshStart/issues/197)) ([823f312](https://github.com/bagdeli/KavoshStart/commit/823f312686390ba158148f8ed9dcf2fac5c56c71))

## [8.1.0](https://github.com/bagdeli/KavoshStart/compare/v8.0.0...v8.1.0) (2026-10-24)


### Features

* **deploy:** proportionate native maintenance, recovery and update cadence ([#195](https://github.com/bagdeli/KavoshStart/issues/195)) ([0757b70](https://github.com/bagdeli/KavoshStart/commit/0757b70b0825d52b68a39b563c61bf2c10138d5d)), closes [#190](https://github.com/bagdeli/KavoshStart/issues/190)


### Bug Fixes

* **governance:** retry partial GitHub API PR-file reads ([#187](https://github.com/bagdeli/KavoshStart/issues/187)) ([63df9c0](https://github.com/bagdeli/KavoshStart/commit/63df9c0c1506e8e1f0fbae96e94fe71d1951ef76)), closes [#186](https://github.com/bagdeli/KavoshStart/issues/186)

## [8.0.0](https://github.com/bagdeli/KavoshStart/compare/v7.2.0...v8.0.0) (2026-10-24)


### ⚠ BREAKING CHANGES

* **governance:** T2 projects use owner-operated delivery by default. Scope tracking and dedicated test infrastructure are optional.

### Features

* **governance:** default to sole-owner delivery; opt in team assurance ([#193](https://github.com/bagdeli/KavoshStart/issues/193)) ([ba5d425](https://github.com/bagdeli/KavoshStart/commit/ba5d4255b95b94456d2d4f36485df6ee437117e7)), closes [#189](https://github.com/bagdeli/KavoshStart/issues/189)

## [7.2.0](https://github.com/bagdeli/KavoshStart/compare/v7.1.3...v7.2.0) (2026-10-24)


### Features

* **release:** guard Test staging through the existing RC path ([#185](https://github.com/bagdeli/KavoshStart/issues/185)) ([9a96eca](https://github.com/bagdeli/KavoshStart/commit/9a96eca1da9ca3fee566a5122920dbac0cd955ea))

## [7.1.3](https://github.com/bagdeli/KavoshStart/compare/v7.1.2...v7.1.3) (2026-10-23)


### Documentation

* **standard:** clarify CI, environment and release evidence ([#181](https://github.com/bagdeli/KavoshStart/issues/181)) ([5fbd07f](https://github.com/bagdeli/KavoshStart/commit/5fbd07f4933e793ff8e13d2cc60f35048c633d28))

## [7.1.2](https://github.com/bagdeli/KavoshStart/compare/v7.1.1...v7.1.2) (2026-10-23)


### Bug Fixes

* **integrity:** reconcile scoped CI, runner aliases and authoring contracts ([#178](https://github.com/bagdeli/KavoshStart/issues/178)) ([dd3ef1a](https://github.com/bagdeli/KavoshStart/commit/dd3ef1a8b2cfb17261b32f2dd511571fb2d94c7e))

## [7.1.1](https://github.com/bagdeli/KavoshStart/compare/v7.1.0...v7.1.1) (2026-10-22)


### Bug Fixes

* **governance:** preserve read-only UI-2 Actions receipt access ([#171](https://github.com/bagdeli/KavoshStart/issues/171)) ([9a23fa0](https://github.com/bagdeli/KavoshStart/commit/9a23fa093b05e8894d491ae6d3f6893fae9dfcfe))

## [7.1.0](https://github.com/bagdeli/KavoshStart/compare/v7.0.0...v7.1.0) (2026-10-19)


### Features

* **ci:** support opt-in per-job self-hosted runner profiles ([8d25dd7](https://github.com/bagdeli/KavoshStart/commit/8d25dd788c0850a7acf1313176dc181ff8340260))

## [7.0.0](https://github.com/bagdeli/KavoshStart/compare/v6.0.0...v7.0.0) (2026-10-19)


### ⚠ BREAKING CHANGES

* **ci:** self-hosted CI trust ADRs and exact runner selectors are governed by the human owner and source-bound, scoped operational evidence. No automatic consumer runner changes.

### Features

* **policy:** source-owned assurance, scoped migration proof and public privacy ([8abd76b](https://github.com/bagdeli/KavoshStart/commit/8abd76b971f57d32a60fb0dee359a8b9855f76ff))


### Bug Fixes

* **ci:** bounded runner trust profiles and owner-only metered GitHub consent ([3a392ca](https://github.com/bagdeli/KavoshStart/commit/3a392ca4b1c50e0281b2e28f120a1e21e06e1087)), closes [#156](https://github.com/bagdeli/KavoshStart/issues/156) [#157](https://github.com/bagdeli/KavoshStart/issues/157)

## [6.0.0](https://github.com/bagdeli/KavoshStart/compare/v5.0.0...v6.0.0) (2026-10-18)


### ⚠ BREAKING CHANGES

* **ci:** support isolated private self-hosted runners and per-run hosted consent ([#154](https://github.com/bagdeli/KavoshStart/issues/154))

### Features

* **ci:** support isolated private self-hosted runners and per-run hosted consent ([#154](https://github.com/bagdeli/KavoshStart/issues/154)) ([f415462](https://github.com/bagdeli/KavoshStart/commit/f4154622c3d8f2b16446a69dc653598b17d7ceca))

## [5.0.0](https://github.com/bagdeli/KavoshStart/compare/v4.0.0...v5.0.0) (2026-10-17)


### ⚠ BREAKING CHANGES

* **policy:** Private GitHub Actions require hosted runners and UI providers are consumer-selected and exactly pinned.

### Features

* **policy:** enforce private hosted-only CI and vendor-neutral standards ([#142](https://github.com/bagdeli/KavoshStart/issues/142)) ([65201d8](https://github.com/bagdeli/KavoshStart/commit/65201d85f5fc6faca6a3c1f1019b9a9f139a94fa)), closes [#141](https://github.com/bagdeli/KavoshStart/issues/141)


### Bug Fixes

* **conformance:** drain Terraform version output under pipefail ([#145](https://github.com/bagdeli/KavoshStart/issues/145)) ([9bb53ac](https://github.com/bagdeli/KavoshStart/commit/9bb53acf2b1ea25fdd4b6c1754a233ac969cf5fa)), closes [#136](https://github.com/bagdeli/KavoshStart/issues/136)


### Documentation

* **licensing:** explicitly permit AGPL after case-specific licence-compatibility, network-source and contract-obligation review ([#148](https://github.com/bagdeli/KavoshStart/pull/148)) ([2d7e2b1](https://github.com/bagdeli/KavoshStart/commit/2d7e2b15bdc209018c1f554ae00f10a0317e6d63))

## [4.0.0](https://github.com/bagdeli/KavoshStart/compare/v3.0.2...v4.0.0) (2026-10-15)


### ⚠ BREAKING CHANGES

* **governance:** Optional risk-based continuous-acceptance and stricter UI-2 source-bound verification require an explicit new major KavoshStart release and consumer migration. Existing pinned v3 consumers are unchanged.

### Features

* **governance:** proportional QA and source-bound project controls ([#131](https://github.com/bagdeli/KavoshStart/issues/131)) ([67a6925](https://github.com/bagdeli/KavoshStart/commit/67a69254c1299b1cb2aaf87c8b29335fdbcca350)), closes [#130](https://github.com/bagdeli/KavoshStart/issues/130)

## [3.0.2](https://github.com/bagdeli/KavoshStart/compare/v3.0.1...v3.0.2) (2026-10-15)


### Bug Fixes

* **main-guard:** preserve valid release check history ([#135](https://github.com/bagdeli/KavoshStart/issues/135)) ([1a0e2f8](https://github.com/bagdeli/KavoshStart/commit/1a0e2f8f36a147f243977f3d5d6fa65f8849ac8e))
* **main-guard:** retain newer valid merge evidence ([#133](https://github.com/bagdeli/KavoshStart/issues/133)) ([a723fc3](https://github.com/bagdeli/KavoshStart/commit/a723fc36c4e91a375b41a3aaf51c00313aeec688))

## [3.0.1](https://github.com/bagdeli/KavoshStart/compare/v3.0.0...v3.0.1) (2026-10-15)


### Bug Fixes

* **acceptance:** complete bounded artifact transport ([#128](https://github.com/bagdeli/KavoshStart/issues/128)) ([e521d4f](https://github.com/bagdeli/KavoshStart/commit/e521d4fabcd40a2c39c7e683b45dc6a8e05d9463))

## [3.0.0](https://github.com/bagdeli/KavoshStart/compare/v2.1.0...v3.0.0) (2026-10-15)


### ⚠ BREAKING CHANGES

* **acceptance:** v3 introduced source-bound receipts for scoped assertions. See the tagged version for the original integration contract.

### Features

* **acceptance:** verify source-bound acceptance receipts ([#122](https://github.com/bagdeli/KavoshStart/issues/122)) ([6848c4e](https://github.com/bagdeli/KavoshStart/commit/6848c4e50bbfb74b6631a84457a7a25e4c152abe))


### Bug Fixes

* **release:** keep generated gate scripts literal ([#126](https://github.com/bagdeli/KavoshStart/issues/126)) ([19a4c2b](https://github.com/bagdeli/KavoshStart/commit/19a4c2bbe1b2b3f94fa447cc97ebe09da277e982)), closes [#125](https://github.com/bagdeli/KavoshStart/issues/125)

## [2.1.0](https://github.com/bagdeli/KavoshStart/compare/v2.0.6...v2.1.0) (2026-10-09)


### Features

* **portfolio:** add private supervisor reference implementation ([#116](https://github.com/bagdeli/KavoshStart/issues/116)) ([2a6a0c9](https://github.com/bagdeli/KavoshStart/commit/2a6a0c9f1d8c5e7f85c2a3e13c99aa66ec9ee0de))
* **profile:** add composable project capability axis ([#113](https://github.com/bagdeli/KavoshStart/issues/113)) ([ad9798c](https://github.com/bagdeli/KavoshStart/commit/ad9798c122e697ad7ec3b28d013b881f2c79f08a))
* **standard:** add generated machine-readable rule registry ([#112](https://github.com/bagdeli/KavoshStart/issues/112)) ([1bef8bd](https://github.com/bagdeli/KavoshStart/commit/1bef8bd8bfb2d83862e0ee2c8f66e67001040cd7))


### Bug Fixes

* **release:** bridge trusted release verification into required checks ([#115](https://github.com/bagdeli/KavoshStart/issues/115)) ([7f97dd1](https://github.com/bagdeli/KavoshStart/commit/7f97dd17c00e894708edd0e7dd01ca1efec2f722))
* **release:** make release PR checks ruleset eligible ([#114](https://github.com/bagdeli/KavoshStart/issues/114)) ([258c867](https://github.com/bagdeli/KavoshStart/commit/258c86763e68fa15a6c26059ae5565481b47abba))
* **release:** publish trusted verification as commit statuses ([#118](https://github.com/bagdeli/KavoshStart/issues/118)) ([bb52ddc](https://github.com/bagdeli/KavoshStart/commit/bb52ddc4c37037f707737a5c3152b41f1958aeec))
* **release:** verify bot release PRs by trusted dispatch ([#108](https://github.com/bagdeli/KavoshStart/issues/108)) ([9830b80](https://github.com/bagdeli/KavoshStart/commit/9830b804feeb67f61d98158fee5c3c445261cfc2))

## [2.0.6](https://github.com/bagdeli/KavoshStart/compare/v2.0.5...v2.0.6) (2026-10-09)


### Bug Fixes

* **release:** add portable release artifact adapter ([#107](https://github.com/bagdeli/KavoshStart/issues/107)) ([d80536f](https://github.com/bagdeli/KavoshStart/commit/d80536fec3e0722d5bd331cca7a75578d65235d5))
* **scaffold:** remove legacy PR line-cap rendering value ([#105](https://github.com/bagdeli/KavoshStart/issues/105)) ([11d488b](https://github.com/bagdeli/KavoshStart/commit/11d488b9db693642ba838cb504cf14ca451a410a))

## [2.0.5](https://github.com/bagdeli/KavoshStart/compare/v2.0.4...v2.0.5) (2026-10-09)


### Bug Fixes

* **source:** classify release provenance and standards citations correctly ([#100](https://github.com/bagdeli/KavoshStart/issues/100)) ([e38434e](https://github.com/bagdeli/KavoshStart/commit/e38434efcb6e988b9d80dc65198a83d8fa6b4415))

## [2.0.4](https://github.com/bagdeli/KavoshStart/compare/v2.0.3...v2.0.4) (2026-10-09)


### Bug Fixes

* **runtime:** remove hidden gh dependency from reusable control plane ([#97](https://github.com/bagdeli/KavoshStart/issues/97)) ([ac9064c](https://github.com/bagdeli/KavoshStart/commit/ac9064ca39dbd68ace137b726842e442a11da7dd))

## [2.0.3](https://github.com/bagdeli/KavoshStart/compare/v2.0.2...v2.0.3) (2026-10-09)


### Bug Fixes

* **source:** allow exact SHAs in docs audit provenance ([#92](https://github.com/bagdeli/KavoshStart/issues/92)) ([4b6995a](https://github.com/bagdeli/KavoshStart/commit/4b6995a63ce1748f670b39350225470bcf874753))

## [2.0.2](https://github.com/bagdeli/KavoshStart/compare/v2.0.1...v2.0.2) (2026-10-09)


### Bug Fixes

* **ci:** make self-hosted trust contract implementation-neutral ([#88](https://github.com/bagdeli/KavoshStart/issues/88)) ([e04c807](https://github.com/bagdeli/KavoshStart/commit/e04c807afbdee84905ef4ffd4e681a029e4224ed))

## [2.0.1](https://github.com/bagdeli/KavoshStart/compare/v2.0.0...v2.0.1) (2026-10-09)


### Bug Fixes

* **governance:** honor declared CI and release adapters ([#85](https://github.com/bagdeli/KavoshStart/issues/85)) ([9d059c1](https://github.com/bagdeli/KavoshStart/commit/9d059c1ff8909a8307841d5cf6873c98b702dd6f))

## [2.0.0](https://github.com/bagdeli/KavoshStart/compare/v1.7.1...v2.0.0) (2026-10-09)


### ⚠ BREAKING CHANGES

* **standard:** KavoshStart v2 replaces universal PR size gates and owner-only mechanical merges with risk/evidence governance, delegated low/medium merge, outcome-based command/release contracts, and explicit continuation/acceptance separation.

### Features

* **standard:** generalize risk evidence and delegated merge ([#73](https://github.com/bagdeli/KavoshStart/issues/73)) ([15e94c1](https://github.com/bagdeli/KavoshStart/commit/15e94c180fd62dde68a7ee88fe2f61fbf94d7900)), closes [#72](https://github.com/bagdeli/KavoshStart/issues/72)


### Bug Fixes

* **governance:** require ADR for breaking control-plane changes ([#79](https://github.com/bagdeli/KavoshStart/issues/79)) ([ba5098f](https://github.com/bagdeli/KavoshStart/commit/ba5098f1d2c9fb2c76a9692ebc4117ecd61a1d66))
* **main-guard:** tolerate post-merge PR association lag ([#82](https://github.com/bagdeli/KavoshStart/issues/82)) ([71b50c5](https://github.com/bagdeli/KavoshStart/commit/71b50c5f5b23c682bc960690347393c9b84e7fb6))

## [1.7.1](https://github.com/bagdeli/KavoshStart/compare/v1.7.0...v1.7.1) (2026-10-09)


### Bug Fixes

* **standard:** make self-hosting identity unambiguous ([#70](https://github.com/bagdeli/KavoshStart/issues/70)) ([ba3e81e](https://github.com/bagdeli/KavoshStart/commit/ba3e81e18d3f19e6568d45fc5c438d00cd147eb2))

## [1.7.0](https://github.com/bagdeli/KavoshStart/compare/v1.6.0...v1.7.0) (2026-10-09)


### Features

* **standard:** close lifecycle and acceptance gaps ([#67](https://github.com/bagdeli/KavoshStart/issues/67)) ([488d72d](https://github.com/bagdeli/KavoshStart/commit/488d72d6e7b59adb2bf72bc5a992f605be9bcb85))

## [1.6.0](https://github.com/bagdeli/KavoshStart/compare/v1.5.0...v1.6.0) (2026-10-09)


### Features

* **acceptance:** enforce continuous evidence flow ([#61](https://github.com/bagdeli/KavoshStart/issues/61)) ([ec36661](https://github.com/bagdeli/KavoshStart/commit/ec36661cc66e5c76c68bd91cde52c17347513cdb))
* **deploy:** enforce persistent environment conformance ([#59](https://github.com/bagdeli/KavoshStart/issues/59)) ([d8575ee](https://github.com/bagdeli/KavoshStart/commit/d8575ee83757de5a745ef7635a130ce6e3456b19))
* **release:** add gated Test release candidates ([#60](https://github.com/bagdeli/KavoshStart/issues/60)) ([aaf4fd6](https://github.com/bagdeli/KavoshStart/commit/aaf4fd6cff32cdf90ad924ac1085336913ed5477))


### Bug Fixes

* **governance:** handle reusable caller timeouts ([#52](https://github.com/bagdeli/KavoshStart/issues/52)) ([9edab4c](https://github.com/bagdeli/KavoshStart/commit/9edab4cfe62a0516b06d762942dc8fc9cc3eee20))
* **health:** treat public standard Actions minutes as free ([#63](https://github.com/bagdeli/KavoshStart/issues/63)) ([8ecbcc4](https://github.com/bagdeli/KavoshStart/commit/8ecbcc482888a8cf3d9f8db4930ac37c4f3b73ab))
* **release:** repair interrupted 1.6 transaction ([#64](https://github.com/bagdeli/KavoshStart/issues/64)) ([02c81e6](https://github.com/bagdeli/KavoshStart/commit/02c81e690c01a0c2802175d9eab0c1d7173229ef))

## [1.5.0](https://github.com/bagdeli/KavoshStart/compare/v1.4.0...v1.5.0) (2026-10-02)


### Features

* **policy:** finish bounded free-only authorization controls ([#47](https://github.com/bagdeli/KavoshStart/issues/47)) ([8f2dd43](https://github.com/bagdeli/KavoshStart/commit/8f2dd435b886a84feac929cf6aeca0f63058c58b))

## [1.4.0](https://github.com/bagdeli/KavoshStart/compare/v1.3.1...v1.4.0) (2026-10-02)


### Features

* **ci:** add local-only T1 static validation ([9fe44f6](https://github.com/bagdeli/KavoshStart/commit/9fe44f66db71d0803c6255ed21b1a05b52f6c5ea)), closes [#32](https://github.com/bagdeli/KavoshStart/issues/32)


### Bug Fixes

* **health:** close green status reports ([737adc6](https://github.com/bagdeli/KavoshStart/commit/737adc65ae52383721c52265731fdb061f547c6b))

## [1.3.1](https://github.com/bagdeli/KavoshStart/compare/v1.3.0...v1.3.1) (2026-10-02)


### Bug Fixes

* **health:** clear legacy tag and stale branch findings ([cdb1699](https://github.com/bagdeli/KavoshStart/commit/cdb16998087f3fd889b62849f9905f1325222572))

## [1.3.0](https://github.com/bagdeli/KavoshStart/compare/v1.2.0...v1.3.0) (2026-10-01)


### Features

* **vnext:** enforce authorized free-only operations ([d0f03bb](https://github.com/bagdeli/KavoshStart/commit/d0f03bbc7752bff11c55ff431bd0b11bfe1257a9)), closes [#34](https://github.com/bagdeli/KavoshStart/issues/34)


### Bug Fixes

* **privacy:** separate public and private control surfaces ([8042db7](https://github.com/bagdeli/KavoshStart/commit/8042db77b95f431471cf89eca252f6b04f5f255a))

## [1.2.0](https://github.com/bagdeli/KavoshStart/compare/v1.1.0...v1.2.0) (2026-09-26)


### Features

* **governance:** machine-check SEC-2, SEC-3, SEC-4, SRC-7, guard wiring and AI section ([#12](https://github.com/bagdeli/KavoshStart/issues/12)) ([9c76bf8](https://github.com/bagdeli/KavoshStart/commit/9c76bf895b18418fe8ebb259fbad7815f05d1a76))
* **portfolio:** Layer O supervisor detects disabled enforcement from outside ([#19](https://github.com/bagdeli/KavoshStart/issues/19)) ([4ad1668](https://github.com/bagdeli/KavoshStart/commit/4ad16689661a63aa1c2ed71c57eabbe062f6a51b))
* **release:** gated release pipeline with exact version pins ([#10](https://github.com/bagdeli/KavoshStart/issues/10)) ([8c10fb8](https://github.com/bagdeli/KavoshStart/commit/8c10fb82079529fd16ad42c8f20f898aeb13ab90))
* **runner:** runner by visibility — private repos self-hosted, public repos GitHub-hosted ([#22](https://github.com/bagdeli/KavoshStart/issues/22)) ([a9d4be0](https://github.com/bagdeli/KavoshStart/commit/a9d4be0df39ade0cb61abbf9f09bdd2f923a7146))


### Bug Fixes

* **deploy:** expand/contract migrations, mandatory backup, clean per-version releases ([#13](https://github.com/bagdeli/KavoshStart/issues/13)) ([a7efdcc](https://github.com/bagdeli/KavoshStart/commit/a7efdcc52095398f49652d3e6d6413a833f51c35))
* **health:** exact type labels, direct pushes, attribution; harden templates ([#14](https://github.com/bagdeli/KavoshStart/issues/14)) ([3a6027c](https://github.com/bagdeli/KavoshStart/commit/3a6027c63c8eadfe44d3cad53aa535e60edbbed6))
* **main-guard:** missing required checks are violations ([#11](https://github.com/bagdeli/KavoshStart/issues/11)) ([56478f3](https://github.com/bagdeli/KavoshStart/commit/56478f30a2674ab2cfe770d0998a181d0a43d088))
* **release:** tag releases as plain vX.Y.Z ([#23](https://github.com/bagdeli/KavoshStart/issues/23)) ([c5987f8](https://github.com/bagdeli/KavoshStart/commit/c5987f81d9e0882a82f5446c4f8f436e9f912816))

## [1.1.0](https://github.com/bagdeli/KavoshStart/compare/KavoshStart-v1.0.0...KavoshStart-v1.1.0) (2026-09-26)


### Features

* **governance:** machine-check SEC-2, SEC-3, SEC-4, SRC-7, guard wiring and AI section ([#12](https://github.com/bagdeli/KavoshStart/issues/12)) ([9c76bf8](https://github.com/bagdeli/KavoshStart/commit/9c76bf895b18418fe8ebb259fbad7815f05d1a76))
* **portfolio:** Layer O supervisor detects disabled enforcement from outside ([#19](https://github.com/bagdeli/KavoshStart/issues/19)) ([4ad1668](https://github.com/bagdeli/KavoshStart/commit/4ad16689661a63aa1c2ed71c57eabbe062f6a51b))
* **release:** gated release pipeline with exact version pins ([#10](https://github.com/bagdeli/KavoshStart/issues/10)) ([8c10fb8](https://github.com/bagdeli/KavoshStart/commit/8c10fb82079529fd16ad42c8f20f898aeb13ab90))
* **runner:** runner by visibility — private repos self-hosted, public repos GitHub-hosted ([#22](https://github.com/bagdeli/KavoshStart/issues/22)) ([a9d4be0](https://github.com/bagdeli/KavoshStart/commit/a9d4be0df39ade0cb61abbf9f09bdd2f923a7146))


### Bug Fixes

* **deploy:** expand/contract migrations, mandatory backup, clean per-version releases ([#13](https://github.com/bagdeli/KavoshStart/issues/13)) ([a7efdcc](https://github.com/bagdeli/KavoshStart/commit/a7efdcc52095398f49652d3e6d6413a833f51c35))
* **health:** exact type labels, direct pushes, attribution; harden templates ([#14](https://github.com/bagdeli/KavoshStart/issues/14)) ([3a6027c](https://github.com/bagdeli/KavoshStart/commit/3a6027c63c8eadfe44d3cad53aa535e60edbbed6))
* **main-guard:** missing required checks are violations ([#11](https://github.com/bagdeli/KavoshStart/issues/11)) ([56478f3](https://github.com/bagdeli/KavoshStart/commit/56478f30a2674ab2cfe770d0998a181d0a43d088))

## Changelog

Managed by release-please from Conventional Commits.
