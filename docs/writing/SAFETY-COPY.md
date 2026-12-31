# The safety copy on the laptop (31 December 2026)
Folder `Downloads/LegendsOfIndia-Safety-Copy`, in it `AoeLikex.git` (32 GB), `only-on-this-PC` (236 MB) and `READ-ME.txt`.

| proof | result |
|---|---|
| 1. all branches, same commit as on GitHub (`git ls-remote` against `git for-each-ref`, 21:20 local time) | 18 of 18 the same, list below; no tags on GitHub |
| 2. not shallow, not partial, leans on no other folder | yes |
| 3. `git fsck --full --no-dangling` | code 0, not one line of complaint, 535 s |
| 4. newest wizardly-curie-rkbddg (226e4e69) taken out of the copy alone, every address but localhost blocked | 8297 files, 0 changed; Version 119 starts, the lesson runs (2563 things on the map, clock running); 0 missing files, 0 faults, 0 calls to the outside |
| 5. what is not on GitHub | below |

Also in the copy, under `refs/laptop/<commit>`: 99 commits that lay only in old clones on this laptop (list below). All 823 objects of them are readable. `only-on-this-PC`: 1296 files of the old clones (changed or never committed) that exist nowhere else, compared by size after copying.

**The copy lies on the same drive as everything else.** If branches are taken off GitHub, a second copy on another drive is needed before, or this drive holds the only one.

## The 18 branches
```
ef8dfc9cb16a356e1bfd64f8bba14ad1550fc6e9 refs/heads/claude/adoring-ritchie-y7haud
297590efdb1494295d1a0e4c368313cf755f3ebf refs/heads/claude/build-chola
7518f63c02881d67c9de3b6917226bed279596d8 refs/heads/claude/build-lachit
3fbf766d75da0ca45e58543e7688d45d22c160bf refs/heads/claude/build-rudrama
c8d1b356e1100b8b1027b63305f041d5017174c2 refs/heads/claude/figures-1
752c8709ff3919ce9545ee9f434d605b613f7dc9 refs/heads/claude/figures-2
b6f7faa9185fcc0edfb9a0f55c83f9000d808111 refs/heads/claude/laptop-reports
57119da5f2fdee079304d9bbc62bb5f8cbe7aca0 refs/heads/claude/legends-handover-laptop
feded4ccfa315c07501c718b3928119e378a6868 refs/heads/claude/modest-sagan-l4ucci
73c7d9c0746279bb1ba3344c41f8baff5b09dc7c refs/heads/claude/render-a
042df3497e95e7fe5f50cc153d1e4eb39fe32d90 refs/heads/claude/render-b
e157c31d19f6d0d4f0bc8b5e48ab39b3bcd80222 refs/heads/claude/render-c
a0fd5b626f22baff4e34b0e04c499da778f5ed03 refs/heads/claude/render-d
cc9bfcb9943493a80972fbcd6b4a7c7fa0ba2ab9 refs/heads/claude/render-e
7f51879d42e05eb5da0232efecabdc57b41033f8 refs/heads/claude/render-f
816e5fe4d7035d1dc7cbde273fb467dc80aefcbe refs/heads/claude/render-g
2824637dde360f5dc0856612ca6420d657dd5ee5 refs/heads/claude/vigilant-bell-0fwbxz
226e4e69473f0387668ef277654078c140903f52 refs/heads/claude/wizardly-curie-rkbddg
```
## The 99 commits, with the folder where they lay
```
0487a8cc9f19d490aec733c1182231b67053b1c8 AgeOfIndiaWork/houses-c-9b3dba
0a21a568a00585b7f8272657f2a6bce16ca014a3 Downloads/Age of India/full/rep
0db27101cdf081a424e4bd6c07d67ea665490a85 Downloads/Age of India/browsers/AoeLikex
110d2cc22389cfb5d15a59213f54a668fce94f2a Downloads/Age of India/full/rep
114b7c4902845a26b237b37e69f7cd502c8ef308 AgeOfIndiaWork/partd-street/face
122862b60990462545a5d85dad9290e4c5080527 AgeOfIndiaWork/houses-c-9b3dba
194ce8461c348b310d70b813ddbfac29d3af5f41 AgeOfIndiaWork/houses-c-9b3dba
1c4d6182bddcb498e8d403e9bc7b8164ff82c526 Downloads/Age of India/teaser/reports
1ed561e3aa49bbc632d52fd57b55968ee7c03f0f Downloads/Age of India/full/stack
1f469c6f47247f211e62c0ba85a75ad8799e6786 Downloads/Age of India/full/stack
1fd568427355bb1e0a223c007fb025cce924651a Downloads/Age of India/browsers/AoeLikex
205fdd3c29b8b3748195db4769e925854ef1b749 Downloads/Age of India/full/stack
234f60d1d193c97b39a85ef42c9f99ea29f465de AgeOfIndiaWork/partd-street/face
2545a2a5fe2952c422b3316f1cf7a3d125198ae2 Downloads/Age of India/browsers/AoeLikex
27d9f072944642bc15dcf82aa25d94a6cb5d1809 Downloads/Age of India/full/stack
29da77872785dda87c707ec3c633086760586c20 AgeOfIndiaWork/lamps-laptop
2a057f61983854b4bf01cdb47f46d2d2ebf1d71b AgeOfIndiaWork/partd-street/face
2a33a592e8f538121b2e09b33b726b0f8c11793c AgeOfIndiaWork/partd-street/face
2ba2da00d2a17d72d61cf5e527011f8c02101638 Downloads/Age of India/full/stack
2d3c533e03a5ce4f98c1a8a4fcaf07a4047229a4 AgeOfIndiaWork/houses-c-9b3dba
2ea272619f0da776dbeee0685a0f713a9d497e75 Downloads/Age of India/full/v2/fix
2ecc53131494d34faa9caa5f7d1486b4ee10aec6 Downloads/Age of India/full/v2/fix
306c902c8cc577733402228cb0f0596ff7c871b8 Downloads/Age of India/full/stack
308f901416cf6f9dfa6324733d230b19f32e6e03 Downloads/Age of India/full/stack
332eb29feab49c52378cbe6a710954d096690fbb AgeOfIndiaWork/order19/push
38c003840dbddb7ab2f2836afb282fe3d5730dbe Downloads/Age of India/full/stack
3bfc06716b39febdb6e589d439bb0bb91b677da0 Downloads/Age of India/full/stack
3c0ffb18989f6eded115bd1ea39eb8335f3b643e AgeOfIndiaWork/partd-street/face
420c31550f1ba0667b1b6b5e4665b5f7d6de58d0 Downloads/Age of India/play/seams
44221781a983c76374d8456ae529ad396ed8ee64 AgeOfIndiaWork/partd-street/face
47f949aadb5992f477fb68fcffdca61147f5155c Downloads/Age of India/browsers/AoeLikex
4a6a2b9105bd4d5643c93692c5b11e2d8dd70b16 Downloads/Age of India/full/stack
4afed6710493e157fc0e1720586b462025f8c188 AgeOfIndiaWork/lamps-laptop
4f599335afc1444682c8a7d3f10ba54150c132e2 AgeOfIndiaWork/order19/push
56547dc463586e92e621195b779ed8d2203dbd15 AgeOfIndiaWork/partd-street/face
5feebb16a7f0bf0eb38147d4a57c850cb66c012f Downloads/Age of India/full/stack
624ec3ec07d9cb61302acc97fc1f7eda5d4b5a26 Downloads/Age of India/full/stack
6ada8c3273fc3a633c0565f93818cd14e30f6986 AgeOfIndiaWork/partd-street/face
6cfc2903f71fdbbf435d595756ea24c5588eaa54 Downloads/Age of India/full/stack
6e23a4374d35c7a6f58facdfe8a92e0ec5cb0ae8 Downloads/Age of India/full/stack
7716fedb355b4d2c9eb1d09dc0d149e555e0f512 AgeOfIndiaWork/partd-street/face
7a292767ad7b56cda92e1e58034c5697f4c3c2d3 AgeOfIndiaWork/partd-street/face
7beb611772f8f043bb830875bd1771a3927108b1 Downloads/Age of India/full/v2/fix
7c14498d156d58da2f821536803071f5bd7d6018 Downloads/Age of India/full/stack
813156058c7fdb8bbbfe09ffb4ed368e41e3e1cc AgeOfIndiaWork/partd-street/face
83a175a8a6d797fcec142e9e5f8f9c0d73a55287 Downloads/Age of India/fought/game
86818818e2e30474b902e887b65c1a907731ba61 Downloads/Age of India/browsers/AoeLikex
8bc01077b190241441b72de969e724f450a00180 Downloads/Age of India/full/stack
8c9b9786c2c863224f6c830b64b7eb6dfc47e729 Downloads/Age of India/browsers/AoeLikex
8d8885739872026cb3af29219df9b239f5f4ca8f Downloads/Age of India/browsers/AoeLikex
945c7c6ce8282fd1e63e195d5a47518767f3fda1 Downloads/Age of India/play/reports
955eaf482aa6c14ef750a9f506ff03bc4c0343a3 AgeOfIndiaWork/lamps-laptop
969a3e0d1ffc046afbfea4b43e1bc6c1f1f73a7d Downloads/Age of India/full/stack
9779d583bebdda120e497f3503e202f9416bec04 Downloads/Age of India/full/stack
9a1959da50082fabb1b40349d875a2edccfbf8cf Downloads/Age of India/browsers/AoeLikex
9a579f949dea8d6643d44005fc86350ca56e8efa Downloads/Age of India/full/stack
9e3961828ad294f1ce399a5778b913c7e52641d3 Downloads/Age of India/full/stack
9fe0cd14f04effbb130bdf0005233bd17cbedc58 Downloads/Age of India/play/seams
a05eef9bb8f52ef9805e97c2b4fde7ed83c29a15 AgeOfIndiaWork/houses-c-9b3dba
a4d0bafe82edb9063e8ae82dde8cc09e0a962680 Downloads/Age of India/browsers/AoeLikex
a6c5827c0257d048f63f16d3205cd08748b6b1b2 Downloads/Age of India/full/stack
aae30b7ad14213d459b7f9c707e4e6692f94a6c6 Downloads/Age of India/full/stack
abb13482d6ab93becc310d98473e77727d8cc9b4 AgeOfIndiaWork/partd-street/face
aec0e0980c5cb98cdb2c9640adac0263e60522cf AgeOfIndiaWork/partd-street/face
aefc0a648eb4c892104fafd88ddc448be0ca252a Downloads/Age of India/full/stack
b2f8d8b60c11171cfd7d537ac9b8706d71cb2ea9 Downloads/Age of India/play/seams
b445ad7dddaf5418de13d88a94efd5c1e86f4a92 AgeOfIndiaWork/houses-c-9b3dba
b4929d9476862b0f305638b7e1c750084953b381 Downloads/Age of India/full/stack
bce5f06e83a85926e47f47af03cf9c7c8d7c53eb AgeOfIndiaWork/partd-street/face
bd48a2a13fb1e271d0f4826b849cd606ef55e402 AgeOfIndiaWork/partd-street/face
be737afe8bb2c584a2e4872c3a6a7cacc9a55d24 AgeOfIndiaWork/partd-street/face
c4ef22ebd00a8f1d4ba03e8e6935c4e42b0a4683 Downloads/Age of India/full/stack
c4f1dd1ce4db2907c7e18d0ac6fd99815878a7ca Downloads/Age of India/full/stack
c77af45c389c9fe81914a2998f732f39bfb4b13f Downloads/Age of India/browsers/AoeLikex
c89e8f58934a20375b3b0e7538effde26b887541 AgeOfIndiaWork/lamps-laptop
cf4f9bada932703009d106fca0bccd5c4fdbda0c Downloads/Age of India/full/stack
d0d73c39548298d9622765d620c53729e1135a84 Downloads/Age of India/full/stack
d211bbe7b3d1f849a8e7eadd995c981585627fc7 AgeOfIndiaWork/order15/reports
d32521aa7f0faaee332917b5231f565e1730abe8 Downloads/Age of India/play/seams
d468f5790ef7a2e6a8a3bf79dcf8f3e614826540 AgeOfIndiaWork/houses-c-9b3dba
d7d97738493a2acbfc9824295b60e664615c66bf AgeOfIndiaWork/partd-street/face
d8daf9d1404aba504fd508a33f80e87f4a066c9b Downloads/Age of India/full/stack
dba50862577aaa536bd8c3f77dad98afe15e7724 Downloads/Age of India/full/stack
de61a56187ac3d801c98bacbb98c610b7dcc9a37 Downloads/Age of India/full/stack
e86cf01e92303502eaf6a26d138d32cdf7efefa3 Downloads/Age of India/full/stack
ecae24f122a5aecf47fed00e541c94eb109745a7 Downloads/Age of India/browsers/AoeLikex
ed9dbeabe74d8dd8243207be7afcdc1c86d17050 Downloads/Age of India/full/stack
ee9edcd4e85c3d13d647dc8869bc6efda88a41ba AgeOfIndiaWork/partd-street/face
f25354b890207940331a8797513a50148fb8d568 AgeOfIndiaWork/partd-street/face
f3443bdeaad0489ccb86297e5fc7b8d280f545db AgeOfIndiaWork/partd-street/face
f52f798991af9f050f19ad963bc289d68c27e35d Downloads/Age of India/full/stack
f6ca792eeb93f257ce01cae3518d3568c74137e4 AgeOfIndiaWork/houses-c-9b3dba
f73ff05fb9479bf79fb0eefa3802a54288347334 Downloads/Age of India/full/stack
f9093358509de918c16212859583c8e088f9a0ae Downloads/Age of India/full/stack
fadc15cfed1364fbd074289dfdd83a7b61bd6904 Downloads/Age of India/browsers/AoeLikex
fb82128379fb8a3849484068bb58a24c2a669e1d Downloads/Age of India/browsers/AoeLikex
ff78def38c5cfca1cce1a0ceaf3415362b66543c AgeOfIndiaWork/houses-c-9b3dba
ff994af47775b59a393a94f8534e73a21280047d AgeOfIndiaWork/partd-street/face
ffcfffbe2f52b0108c0b4a57a1f4c7e1c2c0927b AgeOfIndiaWork/partd-street/face
```
## Not on GitHub and not in this copy
| folder | size | what |
|---|---|---|
| AgeOfIndiaWork/houses-c-9b3dba/units | 3.7 GB | raw shapes of the units (3.67 GB only here) |
| AgeOfIndiaWork/order19/all | 1.8 GB | raw shapes (only here) |
| AgeOfIndiaWork/order20/film | 4.3 GB | recordings and cuts of the films of 31 December |
| AgeOfIndiaWork/lamps-laptop/work | 4.4 GB | raw drawings of the lamps |
| AgeOfIndiaWork/order26 | 1.6 GB | spear wall: scenes and pictures |
| AgeOfIndiaWork/order17, order18, order25 | about 3.5 GB | raw pictures and recordings |
| AgeOfIndiaWork/order30 | growing | pictures and scenes of The Drum |
| AgeOfIndiaWork/order28/src/dist | 0.6 GB | the Windows program of Version 119 (can be built again) |
| Downloads/Age of India: station/out, openings/out, openings/run, browsers/out, play/driver, play/work, bench, smooth | 8.5 GB | old test runs of 26 to 30 December |
