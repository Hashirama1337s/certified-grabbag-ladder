# PATCHES: lab paths in the shipped copies

## In plain words
Some lab files name lab folders (a project root in the scorers, folder names in recorded logs and ledger rows). Each shipped copy has those folder names replaced by placeholders from one fixed table, `tools/path_patch.json`, applied in the order below. The substitution is exactly reversible: `tools/check_pins.py` restores each patched file in memory and checks that the restored bytes have the lab sha256. `tools/reproduce.py` replaces the placeholders in its own work copy by work-folder paths before running anything. A few files also carried a scratch-folder path under a personal home folder, or the owner's first name; those strings were removed irreversibly (table "Redacted" below).

## Substitution table (applied in this order; restored in reverse order)

| Entry | Placeholder | What the original names |
|---|---|---|
| R1 | `<V1-FLOOR>` | code folder of our earlier trapdoor release (published kernel) (62 characters) |
| R1b | `<V1-REPO>` | our earlier trapdoor release (repository folder) (51 characters) |
| R1c | `<LABDATA-WIN>` | the lab's ledger folder, Windows form (20 characters) |
| R2 | `<MEMCAP>` | the lab's memory-cap launcher (38 characters) |
| R3 | `<POCKETLAB>` | the lab's tool folder (18 characters) |
| R4 | `<LEAN>` | the Lean 4 + Mathlib project the checks ran in (20 characters) |
| R5 | `<lean>` | same, lower-case form (ledger rows) (20 characters) |
| R6 | `<LABDATA>` | the lab's ledger folder (20 characters) |
| R7 | `<labdata>` | same, lower-case form (ledger rows) (20 characters) |
| R8 | `<v1-repo>` | our earlier trapdoor release, lower-case form (51 characters) |
| R9 | `<LAB-JSON>` | lab project folder, JSON-escaped Windows form (19 characters) |
| R10 | `<LAB-WIN>` | lab project folder, Windows form (17 characters) |
| R11 | `<LAB>` | lab project folder of this line (17 characters) |
| R12 | `<lab>` | same, lower-case form (ledger rows) (17 characters) |

## Patched files

| File | Pinned | Original sha256 | Patched sha256 | Entries (count) |
|---|---|---|---|---|
| code/fb_floor/cert5.py | yes | `003ea2d3cb86eae5122e210d1ceacc5a01430a42ba1b4362647602c010f60921` | `cc21ebf4a12eb984a50619047a81d90f1a072970d632678a130021902f52a157` | R11: 1 |
| code/fb_floor/search/dp.py | no | `29d793640944269c891a1672d5d946fc310a7ee1a95bf7a6f001af629c0c7253` | `486fa4800bfec8ad63651fbcb76b6761f9402df5ae70259656c424503fd716ff` | R11: 1 |
| code/fb_floor/search/gbrun.py | yes | `dba5b4c7b4b0f686d7394536ec9d8d76ebf6172755af9fe491b19a0a0d84100f` | `c4c60fb4c7c15885f29597fab3245a54a276bca68cb71d0c6c6c4280cfa94373` | R11: 1 |
| code/fb_floor/search/mkseed.py | yes | `2dadce852d205f823205e263865f9aa9d64de298eb629f90e8d095b915c6a931` | `26e46a942d74dfa9df2193b614ba3a8e8e2ed0f77f5be1cb7b81ee8d4b18145d` | R11: 1 |
| code/fb_floor/search/reh.py | yes | `a04a5c4ff2d1b09a8f6af29766d78351643ec15604d9a8fa871adfb92a3af683` | `341b2ae8ff0a5fa712d3daafe27fac8a2a112dfbb1e965caab13c96405828b2d` | R11: 1 |
| code/fb_floor/search/rsdp.py | no | `98935670958c92e5f1cd500d7af1455a092a2251f913260b484ccf06b84d8cf4` | `cfc6ce987f36f10a375ff4cdb9c8c75444afcd3f642fb7e83917ec427b7e7e35` | R11: 1 |
| code/fb_floor/search/rsdp2.py | yes | `aa71dd964b3634eb3af596deafd6e6a930f9d41da303b46ce219abd1e38f88ca` | `921224dc4310361fba08d3060d485061feb0c09be1a220cf09623b2e09a64823` | R11: 1 |
| code/lean/ConcatFekete.lab.txt | no | `c9ca237c3ba3c98cf8014dc11df5429735dcfc09012b692ba29ab31e01956b7d` | `b92dada120f23c12a51befd7d30f5fb377b50d0aa4a244ed278a1b41f41c3884` | R12: 1 |
| code/lean/ConcatFekete.lean | yes | `a400834842608dda2b1958a9320c6180bcc9611bc83b0aaa99c15e92daac3f20` | `bd655cfbd282449dcddeeb43e97baf623fe4f47b867b8016a516ab9b1681dabb` | R11: 1 |
| code/lean/NstarRecursion.lab.txt | no | `62b1d774a27445836be0c29bc49254442da94ce28a2ffd20102b8c78094ff15d` | `272be108ab3e52d14607a5cd40a18780fc0670fe7d120bf03eb607b8d511b07f` | R12: 1 |
| code/lean/NstarRecursion.lean | yes | `663e28b9da5a0612f61a63d85de15c79c1931c00acbc0fad884f571915c8cd61` | `a50de23296df1507e7ba7afe63295c5322a7dda9ce9c5f49b28adb7f39ce9e56` | R11: 1 |
| code/lean/ZeroErrorTeeth.lab.txt | no | `926c94edadb6495b41e46cf8e9906b3d05c8e342ac6e1e6d8ac2337dbf9a0bf7` | `59cfe5f5bb977614927478662793b5f2b722f3f2e669881dc6ec4eafd9acabfe` | R12: 1, R1c: 1, R7: 1 |
| code/lean/pocket/PocketLemma.lean | yes | `db8bee7847626793954b7a27a865664c257302c2b68d8d95ec9b232304874891` | `49c1aa6ed634463011890f28ed98a116f5fc71422ae8b816deeacd70fe4efedf` | R11: 1 |
| code/nofb_ceiling/search/ceil_opt.py | no | `ed37fc2e54a7a952b5f6df2feac8b8ce87d84e6488e06e8b7142ff5cb2fe977c` | `78a454c052e3c50ad78cbd2e5df6a79e13fdca2d55eceafd52fdf4597e4bdb2a` | R11: 1 |
| code/nofb_floor/floor_cert.py | yes | `a15a7a0fa463b95cdcb71492927a1c20301fe96a712b193df846d14103688251` | `133fae5fe15e95592b4544eaafb587033a68c2714de37dec76aa3b27c13d6a9c` | R1: 3 |
| code/zero_error/ze5_crosscheck.py | no | `c0e4bcdb346b3c561acd8dd8e66f3a03aa8994316dcc8c86829c7a95aab8a6f8` | `c2839f3ece2b6f932ed16c5a59e8568b5f276e847117aeef8e5a1b6b6f5361a3` | R11: 1 |
| data/nofb_ceiling/K2_M4.cert.json | no | `cbd937429f75cf97d48c2bf627a8464a0c1cf7d0c006c103ca617e4fa92188cb` | `1878b1888d2b54810b403d2c31ad58cf43fbb3f0c5b1e67750ff16c1124f22e6` | R11: 1 |
| data/nofb_ceiling/K2_M5.cert.json | no | `2c891bd2e93eb8901c3b23cd2468508898e35b7b320a3de288e008ff5315284c` | `2c27eb7f3011b3ff622e8086b6afeefbcd295fbcebad63fc3f3dc3ff2d20f2a6` | R11: 1 |
| data/nofb_ceiling/K2_M6.cert.json | no | `65b67dd960221682f244a8ecba0dbdea1c7507c370c821ed6c12cec8c1f7aaca` | `58a2191b0628158aba3d058e35a9284404d1329a071c1fe52784e10900c47f10` | R11: 1 |
| data/nofb_ceiling/K2_M7.cert.json | no | `1194517714c5caa97dc312e9db249e97986af8fd49c86161b527172d460b6b27` | `f5536ba098ca7b9cebd3dcec89873c7e0a405f232442739763d2b7479534a2b3` | R11: 1 |
| data/nofb_ceiling/K2_M8.cert.json | no | `ce0160808abda54a93309cfa0cc871a2b9f59c306adf2ca02a16591a2f677d5a` | `108f7299f6132c4a28cab9e4a0946c777f1e2c8d8e852b2128ffbde521f89ae6` | R11: 1 |
| data/nofb_ceiling/K2_M9.cert.json | no | `11e3ac6900719d5e0d64aa264ce876352fdb63d44150ec1559da13f34d290745` | `1792a8074e1d3862dd8c246698922b03450f38d32b5301963cb84fb6590ba24e` | R11: 1 |
| data/seals/GL3B/BAR-GL3B.md | yes | `a6aecc343f2d7688081504328d340feb3b3399e7373d2534eb32276014012545` | `88518eb3a5a78b28469eda74280fc0540ba47272c824525554c81396a3e58d98` | R1: 3, R11: 26, R1b: 1, R2: 1, R3: 1 |
| data/seals/GL4/BAR-GL4-amend1.md | yes | `69cd7fafd2aa5746dac1f805ff05ba4885472d2961189ff368212caf8a7265e2` | `e0e9b1fcc343ed5bea226536e7b6d823742cb3add63e2cadb1b141bd45a1caaa` | R11: 5 |
| data/seals/GL4/BAR-GL4.md | yes | `a1bac3cd6cd3aeb6a7e9ac6cd2189632295860db88546f40897aa5b2cc414012` | `15b4280e17fd2cbbf51cf696b9280aa1d65618a1750ebef0d43425dd12e9e78f` | R1: 2, R11: 55 |
| data/seals/GL4/verdict_gl4.py | yes | `d8e007ff3cdc4f119e878fb6a13d96dc856c3439f9c949c4735667599796b70c` | `805b9ba33d1910dcfb76d3f9adab78c95bd78945f460973ff9695f79c75eedb0` | R11: 2 |
| data/seals/GL4B/BAR-GL4B.md | yes | `bac409ec0bf9833df5a047c4c528d2dfac20da2d4ed6713030ff18b57296e9b1` | `863f27a43d5e1320eac9cc2638115e122b80b4ef2f1b8049c94ac623fe3b6073` | R11: 25 |
| data/seals/GL4B/VERDICT.json | yes | `ccef17540d5af972124fc61872d2bbe54a02c525be06e4e6b1df24d16a36b08c` | `fbb392c09d8ed41219ab19410a0c1f18b6c414a370a717a4fe76b87235ee71fa` | R11: 1 |
| data/seals/GL4B/verdict_gl4b.py | yes | `f6574c187ed12d0a323d6c621447715628f6c6efc93f814876eef078647193d9` | `a8c001fbc2964bac3ed2bba56d0e02875570827a958282946e2db94498a6b788` | R11: 6 |
| data/seals/GL5/BAR-GL5.md | yes | `58be068cbf1d5e288f7fe0e39f43d5b6e06b307f075f7aadf5877f63b4f6e697` | `2d4f0803f67b48d9e725dd170d9790ba68b84fa9bc518a11f65196990272f44b` | R11: 36 |
| data/seals/GL5/VERDICT.json | yes | `399485fec8682b098df8108326669ecc1049842c71abb7ce83a7b67d614edb62` | `e2b5d75ddcb9d2aab67eba95f020d834bb6ce1b37a4c85583c40fa4d00849d07` | R11: 1 |
| data/seals/GL5/verdict_gl5.py | yes | `94750686527ea05c5d522320dbb5ed6e73a2cb8227cb08a0a1834bdbe40580f5` | `a7e3e9ca015a42360d6fab44465edb2fdde5b29fcb67da9e23559d973f2e7039` | R1: 1, R11: 11 |
| data/seals/GL5B/BAR-GL5B.md | yes | `4784a1d33ed88b819d087bca90e5c622b6da07cbf1df8604a0ebbd30edea1c7d` | `c28c75201ad6b2d77d639e927520f99fe91d469a365e2b4cd27add6e3ac8e186` | R11: 6 |
| data/seals/SC1/BAR-SC1.md | yes | `e98bea0560092738057577de7b944df39572493487ffbb80c2dce65af00f1736` | `632b409e71fbb6e844561c4482c696ad9515883788898f5ec0f926d1abc11e9a` | R11: 18 |
| data/seals/SC2/hashes.txt | no | `c2bc2196fc7b23f1beee60020d51afca1f5903827779acbd04b5e6bbb2443f98` | `9c4bfec6484357732ff5e2f433c006204ae726507c55a23ef0af257f1ff75b34` | R11: 12 |
| data/seals/TD2C/BAR-TD2C.md | yes | `9cf24c7250e6757b271d003c0390cb53055e3c55dbe8834edeb9db92319add98` | `faa17bd12173e96ddde9bf3b03be2f31dcb83f2bc15f9e9c4ab16582fe6fc7a2` | R11: 3, R2: 1, R3: 1 |
| data/seals/ZE4/BAR-ZE4-amend1.md | yes | `27c63d13dcca9c526cadb5edf97a7e4f160ee918dfc4081eca70fc87aaedc841` | `8c75e1934e241bb5379e18e120f1278f6cc377e5b09333f264e5288b34676ea7` | R11: 2 |
| data/seals/ZE4/BAR-ZE4.md | yes | `5fa7bfed68f95e7dedef6221ed08fda1ef3e89a896182dc86f03a5f59966c5eb` | `83a8d7d27c26354d5871d6ca4588df91b0443711733000d02371d5b27a485706` | R11: 3 |
| data/seals/ZE5/BAR-ZE5-amend1.md | yes | `30ecdcb0f6498f0c660859cbc8028892d0b6c1ae51777c11578f3adc524ba8f4` | `3cd81d6da08e2896e42aad6cf4f9e55b7738f39ff6b47842764e2ea802961ccd` | R11: 2 |
| data/seals/ZE5/BAR-ZE5.md | yes | `617a35c50cfbfe415382146323eaa18612704ee64183049acf135c23d7d5e295` | `a645d8f67221df00a4f2e079eb0f169299a60266d5c8a9aae10224d23f28d3b5` | R11: 3 |
| proofs/lab-notes/CLOSED-FORMS-lab.md | no | `1011af0b55921efa71e6b140736cf7d4bdf60d088ed53f25b4a48f1801ae5dcb` | `9ecb6ee4dd73d1b0d77c5bd6b83c4f9bd103ff4601c5462ca2b69607b5486e94` | R11: 1, R2: 1 |
| proofs/lab-notes/POCKET-LEMMA-lab-v1.md | no | `42e42418247d7bb33492fd4fd27c2e82ea825760d7ccbff1eb3b34c5477d7442` | `b0d4a0b36f1ca0d0df7ce1e3ffbbb9201236da83578b4d598626b39ca6419405` | R11: 4 |
| proofs/lab-notes/POCKET-LEMMA-lab-v2.md | no | `6372b909cb2692aa1db65d815faf0c4f43c978d0df2b2d66828e0ace42e41bfb` | `11ceee1487ce6d9214bb3f50d46350b092d698def04aa8d9df941e363ce110f0` | R11: 5 |
| proofs/lab-notes/POCKET-LEMMA-lab-v3.md | no | `62a30ffd94cf129ca48c59ec544105a7230c242f1af3a93a9b7591d955d19cdf` | `c5ea27b8a99458af4db0e2a3d59362fe4d0b77175b5b6414fbbfcd3a25c623ba` | R11: 7 |
| proofs/lab-notes/SLOT-COUPLING-lab.md | no | `c8f9ee75a8c7ac79e0ca6737b3dd452412ddc13dba07b25fc84660d192286885` | `a59be98d2be918fbda30960e0330b83afb846f98779f544f09a08988b37fc484` | R11: 1 |
| proofs/lab-notes/ZERO-ERROR-FEEDBACK-lab-v2.md | no | `4d6afd1b89fda4623242578095996494d948034830968a5c0c03a6f9eaacda00` | `287f5deb8cfdeaf76957cc6b68221b3963a2192be4e01fc3529903adf1b2cede` | R11: 3, R2: 1 |
| referees/LEAN-REPORT.md | no | `bd9a74884455e8119bdede9898bfeb5d7ba51810b5c35f69554bf54064878ac5` | `ae44272f2ad1209a9cde3aee31ca5a9a58f94c14f78380f9257ffbc3565915a0` | R4: 1 |
| referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md | no | `dbfe1ab5e7f5961da02a765c506bdfbc0a15076d0225a97d4fa8c19d1c4f76bd` | `d011ae83f0f8d6de4ac167a23595885563259e22aafad9431b6d74dc1fe2c548` | R11: 1 |
| referees/REFEREE-GL3A.md | no | `b411bf7608e8e8fbae6a81e5965703d24fa979b96a8572d6582e73295c80b13d` | `b3263932ab9b83c473f07fefe84fd8580c9846a7320aef1171ce051843206dce` | R11: 1 |
| referees/REFEREE-GL3B.md | no | `a0abbfc0fb9e22c342c371b39fbccc2e65ba4b422c7df0e25b3e7b32f929da21` | `a3b56110f79cfed37dc6a89d9bb8b1d07f9a3aacfbddf4f2aba52d9072283b84` | R11: 1 |
| referees/REFEREE-POCKET-LEMMA.md | no | `d87fc3819bf6b96260f15ebf3cba2b0946f4812a149d4970785618fb5fd5edf2` | `68e8f96f17129db3adeec2247ee0858983a43d5b00dc28fe5d697b8ac5098396` | R11: 2 |
| referees/REFEREE-SEATB-GL1.md | no | `efe484cc6d80f4504cb63999aca65442afc2b5785f098344a7ba717aa5e4dab4` | `ccd5cd19d3e2a23fab88205d99df3f32d512f2c4d079924e9bb8393d20c6bb87` | R11: 1 |
| referees/REFEREE-ZERO-ERROR-FEEDBACK.md | no | `b76b98629231971c2d1e4de93601daa4f13e75ef18fbe4b8bd394c93951d093e` | `4ea0c6f4390b03a35afa0a25b2ac1bcc9f437e000aaa3015d2137892e40bfb1c` | R11: 1 |
| referees/REFEREE-ZERO-ERROR-FIRST-ROUND.md | no | `299e7f25c79d4528fd45526ee7f59a3d3345dae434931d1debb475fd84d41cc1` | `69017dae0e9d40359abe1e2c3960112d9ea563bd114ec7afa267844d1deeab3a` | R11: 1 |

## Redacted

Removed irreversibly: personal home-folder paths of scratch copies (replaced by "[a scratch folder on the lab machine, redacted]"), the owner's first name (replaced by "the owner"), and the word for the scratch folder. These files also had the path table applied, but they are not in `tools/path_patch.json`, because they cannot be restored. Their pins are marked "redacted" in `tools/pins.json`. In the two Lean files `code/lean/ClosedFormM4.lean` and `ClosedFormM4Teeth.lean` only header comments changed: three lab locators (a lab proof file with line numbers, a lab referee report, a lab Lean path) were replaced by the package paths `proofs/CLOSED-FORMS.md` Sec. 3, `referees/REFEREE-CLOSEDFORM-SLOTCOUPLING.md` and `code/lean/NstarRecursion.lean`; no Lean statement or proof line changed.

| File | Original sha256 | Shipped sha256 | Redactions |
|---|---|---|---|
| code/lean/ClosedFormM4.lean | `1f14000db0afffc063801daa266f78e05a77ec8b350673b98edaf17746bc52fa` | `e96d28bea1ade221b1079b715c78606556d3df69165bf277c34ef3561c8175e0` | 3 header-comment rewrites |
| code/lean/ClosedFormM4Teeth.lean | `bb16d910c65e120b02cef480a76e12f9fd8e6a2ff1a14b033f1c22bbc1d35a8c` | `535766e87b32111569697cbad0216c0183fbe7c053d372ddaaa903f44b6be83b` | 3 header-comment rewrites |
| data/seals/GL2/BAR-GL2.md | `2f5c9f6d90209e078a3b1c6718fd6f726533334bc25b5ab80832aac42ef2dcec` | `24bb6b74667dc34ca3ed6cc3b5ed64767488c29330898de1afd417bebfb46e5c` | 1 |
| data/seals/SC2/BAR-SC2.md | `28c6d3731ab284ab4a29203c1d169bedb43e6dde90f18e6e39bbb47edb8f880a` | `3a808f8a767692ef659debd890db3fd6b75c9c19a7bd80ef78d3cb8971d24e88` | 1 |
| data/seals/SC2/run_sc2.sh | `4debf69ea944532aeeb05f8c218710816843b191bf0b3ae14a655335d99b89de` | `d970bfedf2fada075a09764b630110fd8df4f752d83ccefeac49d896b0efc790` | 1 |
| referees/REFEREE-CONCATENATION.md | `a105b3fe01b5a3c8ea9097752813e95ef3d7223f9555e1257a84b9b38a33698b` | `40473cc38c27f32214ee53601a0ac440e3cf8324d5b656fb2058aad350119076` | 1 |
| referees/REFEREE-GL1.md | `804f9b89ef7103820d808885df6327b70d7b47356e49d690529ad530bb100599` | `684c2325846e78d932c7fbfc620e5e20777fdaef23d707caff0c4f51b698ab46` | 1 |
| referees/REFEREE-GL2.md | `3ee45dde8f776612846a4855078b3ed539a189694fe48e7274d1627c0147480c` | `63f9a3f30cebb1dacc99b49326aaf5c01d0141f6e391804966baa3a582fd44f1` | 1 |
| referees/REFEREE-GL4-R2.md | `51d449eda859b449d72ecbb4b4e0b4cf86f1311c5996802d469c675ae9ce61e1` | `fd1ae02e53d72808833c0d2e9f23f79cc9a9cfe0fcf7af3c5ade2a89da99b95a` | 1 |
| referees/REFEREE-GL4.md | `5dfc0d9ac8cc59a314263f6f5bcd44abc2118d4702e0f6119bfd7ab81b9f863e` | `e5e6f249783c55c26f92d53f759324e08d4939fc665201f3756969b1827d6b63` | 1 |
| referees/REFEREE-GL4B.md | `52df04949170bfc1cf4033153f6af40484bb958c01ea952cadf68cb9098df934` | `c9f13f88ae5a9a022bb1fa7760849ab2b9f9ad5ad098cf3aebffef85983c85ca` | 1 |
| referees/REFEREE-POCKET-COMPANIONS.md | `125a566cbae62e9325c42ea38b2b6510d90ddd326fe1c31cc3db0fe0cd7c73f1` | `2c9a9f013f0a2ebd82b0012c35cea00a58587305c2a3690b303d441c6a218597` | 1, including a prepended release note |
| referees/REFEREE-TD2C.md | `8f7d61fe683438bb1124e1171dd83250b7d79e96bb99dc7e479eea790e3f0365` | `6d6b6c1597ffa7c9f265fcab910c9734f221d731ca35ac5221ad9f691c707c60` | 1 |
