# Glossary - Genjuu Ryodan

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`batches.py check` enforces the rows: where the Japanese has the term, the English must hold one of the forms.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept (the script has none). 王 after a name is a title: King {player}. Name order: Western.
- Romanisation source: official art (none exists for this game), else an earlier patch (none), else the real-world name the
  katakana stands for (Norse, Biblical, German), else Hepburn without macrons.
- Credits: English.
- Abbreviations: none. Full names and terms everywhere; widen the field instead.

## Style rules
- Punctuation: 「」 -> "...", ・・・ and ‥‥ -> ..., ！？ -> !?. No `...!` after every line: keep the pause where the Japanese has it.
- Scenario, openings, ending: a storyteller's voice, past tense, solemn, short centred lines. No contractions.
- Unit and movement descriptions: a manual that enjoys itself; present tense; "it" for beasts, weapons and the undead,
  "they" for corps and people, "she/her" where the Japanese shows a woman (Medusa, Banshee, Succubus, Green Diva).
  Attack names have capitals and no article: Black Flame, its Water Gun.
- Tutorial: friendly teacher, "you", contractions allowed. {hi}..{normal} marks the same term as the Japanese.
- Messages: full short sentences with the punctuation of the Japanese.
- Terms the interface shows on buttons keep their capital: Summon, Resupply All, End, Save.
- Terrain names have 45 pixels: another full word, never an abbreviation (Peak, Hellgate, Icewood, Ice Span, Deep Ice).

## Kingdoms and places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| アースリング | Earthling | | the kingdom, and its people | |
| ベロボルグ | Beloborg | | military empire in the north | Belobolg |
| ノアトゥーン/ノアトゥ－ン | Noatun | | the fairies' land; Norse Noatun | |
| ダゴン | Dagon | | land of the demon beasts | |
| ガルガムン | Gargamun | | realm of the dead, city of the dead | Galgamun |
| ヴァルカンドラ | Valkandra | | the world | Vulcandra |
| ニフルガップ | Niflgap | | dead volcano; Norse Niflheim + Ginnungagap | |
| ナルリング | Narling | | valley with the rope bridge | |
| バルダル | Baldar | | Ring of Baldar, a coral atoll | |
| ゲラン山 | Mount Geran | | | |
| ゲラン山脈 | Geran Mountains/Geran Range | | | |
| エントロープ | Entrope | | the great river | |
| ラザロ | Lazarus | | the strait | |
| ゾハー | Zohar | | the palace in the sky | |
| イシター | Ishtar | | the falls | |
| デンデロ街道 | Dendero Road | | | |
| イーゲル山 | Mount Igel | | German Igel | |
| ドラーヒェンシュタイン | Drachenstein | | Beloborg's capital, a castle | |
| 幻魚島 | Phantom Fish Isle | | shaped like a fish | |
| 多島海 | Sea of Isles | | | |
| 黄泉砂漠 | Yomi Desert | | yomi: the underworld | |
| 魔境門 | Demon Gate | | | |
| 竜のあぎと | Dragon's Maw | | | |

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| スカルカイザー | Skull Kaiser | | the Death Emperor | |
| 死皇帝 | Death Emperor | | | |
| コルヌアイユ | Cornouaille | | queen of the fairies (Breton name) | |
| グリンヒルド | Grinhild | | her daughter | |
| ダイジュ | Daiju | | king of the forest, a great tree | |
| 竜王 | Dragon King | | | |
| ヨルムンガンド | Jormungand | | the Dragon of Ruin | |
| 幻獣旅団 | Genjuu Ryodan | | the army and the title | Phantom Beast Brigade |

## Units
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| へいし/兵士 | Soldier/troops/men | | "Soldier" as a unit name | |
| せんし/戦士 | Warrior | | | |
| にんじゃ/忍者 | Ninja | | | |
| きへい/騎兵 | Cavalry | | | |
| きし/騎士 | Knight | | | |
| せいきし/聖騎士 | Paladin | | | Holy Knight |
| ゆみきへい/弓騎兵 | Horse Archer | | | |
| まどうし/魔道士 | Mage | | | Wizard |
| そうりょ/僧侶 | Priest | | | |
| けんじゃ/賢者 | Sage | | | |
| ゆみへい/弓兵 | Archer | | | |
| なげやりたい/投げ槍隊 | Javelin Corps | | | |
| ききゅうぶたい/気球部隊 | Balloon Corps | | | |
| カタパルト | Catapult | | | |
| カヌーぶたい/カヌー部隊 | Canoe Corps | | | |
| ガレーせん/ガレー船 | Galley | | | |
| たまこめたい/たまこめ隊 | Supply Corps | | hands out ammunition | |
| ファルコンナイト | Falcon Knight | | | |
| ドラゴンナイト | Dragon Knight | | | |
| エルフ | Elf/Elves | | | |
| フェアリー | Fairy | | | |
| ユニコーン | Unicorn | | | |
| マーメイド | Mermaid | | | |
| マーアーチャー | Mer-Archer | | | |
| テンタクルズ | Tentacles | | | |
| ルートマン | Rootman/Rootmen | | | |
| ペガサス | Pegasus | | | |
| ゲンブ | Genbu | | the black tortoise | |
| グリンディーバ | Green Diva | | | |
| ドルイド | Druid | | | |
| ジン | Djinn | | | |
| エルフヒーロー | Elf Hero | | | |
| オーク | Orc | | | |
| ゴーレム | Golem | | | |
| ケンタウロス | Centaur | | | |
| バードマン | Birdman | | | |
| バンシー | Banshee | | | |
| ジャイアント | Giant | | | |
| ワイバーン | Wyvern | | | |
| ダークエルフ | Dark Elf | | | |
| バジリスク | Basilisk | | | |
| メデューサ | Medusa | | | |
| はんぎょじん/半魚人 | Fishman | | | |
| リバイアサン | Leviathan | | | |
| オークシャーマン | Orc Shaman | | | |
| だけんじゃ/堕賢者 | Fallen Sage | | | |
| ガルーダ | Garuda | | | |
| ゴースト | Ghost | | | |
| スケルトン | Skeleton | | | |
| デュラハン | Dullahan | | | |
| フェンリル | Fenrir | | | |
| バンパイア | Vampire | | | |
| サキュバス | Succubus | | | |
| ナイトメア | Nightmare | | | |
| ダークドラゴン | Dark Dragon | | | |
| レイヴン | Raven | | | |
| リッチ | Lich | | | |
| ゾンビアーチャー | Zombie Archer | | | |
| ソウルハンター | Soul Hunter | | | |
| ネクロマンサー | Necromancer | | | |
| いけにえたい/生けにえ隊/いけにえ隊 | Sacrifices/Sacrifice | | maidens who give themselves for mana | |
| おにび/鬼火 | Will-o'-Wisp | | | |
| マグマドラゴン | Magma Dragon | | | |
| マナリス神官 | Manalith Priest | | the 神官 guard a building in the capture scene | |
| 外伝 | Side Story | | mode board (tiles) | |
| フリープレイ | Free Play | | mode board (tiles) | |
| 説得 | JOIN / US! | 11x11 px a bubble | speech bubbles of the capture scene (tiles): 説, then 得; the small second one is US | |
| マナ クレ | MANA / GIVE | 11x11 px a bubble | the same for Orc, Birdman and Fishman, who demand mana | |

## Terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| マナ | Mana/Shatter | | | |
| マナリス | Manalith | | mana + monolith: the pillars that give mana | Manalis |
| マリョク | Magic | | mana gained every turn | |
| 魔法陣 | Magic Circle/Circle | | summoning point; "Circle" in the terrain panel | |
| しょうかん/召喚 | Summon | | | |
| せんりょう/占領 | Captur | | the act; "occupation force" for 占領軍 | |
| ほきゅう/補給 | suppl | | | |
| ぜんほきゅう | Resupply All | | button | |
| こうどうかいすう/行動回数 | Action | | uses left of an attack: "Actions" | |
| 行動ポイント | Action Points | | | |
| ちけいこうか/地形効果 | terrain | | terrain bonus | |
| ライフ | Life | | | |
| ターン | Turn | | | |
| 遠隔 | Ranged/distance/afar | | | |
| 対空 | Anti-Air/Air | | | |
| 射程 | Range | | | |
| せきか/石化 | Stone/Petrif | | status "Stone" | |
| ねむり/眠り | Sleep/Asleep | | status "Sleep" | |
| ゆうわく/誘惑 | Charm | | status "Charm" | |
| ぜんめつ/全滅 | wiped out/wipes out/slain | | status "Slain" | |
| ゾンビ | Zombie | | | |
| 亡者 | the dead/Zombie | | | |
| アンデッド/アンデッドユニット | Undead | | | |
| 昇天 | laid to rest/lay/lays/laying | | holy attacks stop the undead from rising again | |
| 再生 | rise/risen/reborn/rising/revive/revives | | | |
| マナこわし | Shatter | | breaks a Manalith; command, skill and attack | Mana Break |
| ちぢこまる | Withdraw | | into the shell | |
| かたまる | Harden | | | |
| ふくらむ | Inflate | | | |
| こぎだす | Launch | | | |
| ちゃくりく | Land | | | |
| かつぐ | Carry | | the canoe | |
| たいき | Wait | | | |
| ゴッドオーラ | God Aura | | | |
| ダークオーラ | Dark Aura | | | |
| フェアロビクス | Fairobics | | fairy + aerobics | |
| 水の言葉/みずのことば | Water Words | | | |
| いのりの言葉/いのりのことば | Prayer | | | |
| 死者の言葉/ししゃのことば | Death Words/words of the dead | | attack name first | |
| マナボルト | Mana Bolt | | | |
| ファイアブレス | Fire Breath | | | |
| マグマブレス | Lava Breath | | 69 px in the stats screen | |
| デスフォッグ | Death Fog | | | |
| ホーリーランス | Holy Lance | | | |
| ホーリーナイフ | Holy Knife/Holy Knives | | | |
| ロングボウ | Longbow | | | |
| ショートボウ | Short Bow | | | |
| ハスキーボイス | Husky Voice | | | |
| 闇の羽毛/やみのうもう | Dark Plumes | | | |
| 黒い炎/くろいほのお | Black Flame | | | |
| 黒い雨/くろいあめ | Black Rain | | | |
| 黒陽炎/くろかげろう | Black Haze | | a heat haze | |
| ゆれるまなざし | Dazing Gaze | | puts to sleep; 69 px | |
| 忍者歩行/にんじゃほこう | Ninja Walk | | movement type | |
| アニメ | Animation | | setting | |
| シナリオモード | Story Mode | | | |
| ルールせつめい | Tutorial/Rules | | | |

## Decisions from earlier batches
- マナこわし -> Shatter: "Mana Break" is wider than the command window, which can't grow (128 cells at most).
- Unit fields of 8 cells were widened for Dragon Knight, Zombie Archer and Magma Dragon rather than shortening the names.
