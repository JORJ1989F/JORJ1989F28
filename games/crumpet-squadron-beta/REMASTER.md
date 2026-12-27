# Crumpet Squadron Beta: notes on the work

Produced by Jack Orville Rose Jr. The original is `JORJ1989F05/games/crumpet-squadron` and has not been touched.

## What had to stay the same

`js/sim.js`, `js/land.js` and `js/data.js` are byte-identical to version 1.0. They hold every rule, mission, line of dialogue, price, speed, radius and score. The rules run at 120 steps a second and know nothing about drawing. Bugs that live in those files were kept.

## Countries and missions (96)

| # | Country | Rival | Missions | Light plan |
| --- | --- | --- | --- | --- |
| 1 | Buttermere Meadows | Pip Squeaker | First Flutter, Pop Goes the Balloon, Bombs Away, Mostly, Snap Happy, Through the Barn Door, Stop That Train, Whose Runway Is It Anyway, The Nervous Wreck | High summer. Clean sun over the left shoulder, green bounce, cream haze on the far fields. |
| 2 | Mudlark Front | Dame Hilda Thunderclap | Mud in Your Eye, Special Delivery, Up She Goes, Tin Turtles, Barnaby Is in a Puddle, The Large Sausage, Lights Out, Outlook Stormy | Low, raw light under a lid of cloud. Warm lamps and burning ruins against cold mud. |
| 3 | Saltwick Sound | The Ditto Twins | Oh I Do Like to Be Beside, Mail Call, Something Fishy, The Great Bunting Dash, Sausages at Sea, Harbour Lights, Man in the Drink, Ditto, Ditto | Sea light: strong sky fill, silver water, salt in the air. |
| 4 | Soggybottom Fens | Major Marsh Mallow | Parcels in the Post, Read All About Us, Pigeon Fanciers, Dam and Blast, Barrage of Insults, The Postal Round, Marsh Gas, The Soft Option | Flat country, so the sky does the lighting. Mist in the ditches, tulips lit from behind. |
| 5 | Pinefrost Pass | Chef Bruno Souffle | Cold Snap, Under the Viaduct, The Night Express, Rescue on the Rocks, Heavy Traffic, High Tea, The Gingerbread Factory, Dinner Is Served | Hard mountain sun, blue shade, white bounce from below. |
| 6 | Amber Dunes | Madame Loopita Twirl | Sand Dance, Mirage, Water Run, Holiday Snaps, A Touch of Class, Sandstorm, The Desert Sausage, Last Dance | Side light that rakes the ripples. Hot bounce fills every shadow with orange. |
| 7 | The Coconut Isles | Captain Coco Nutt | Follow My Leader, Hot Potato, The Tea Clipper, Treasure Map, Go Fly a Kite, The Carrier Bag, Mind the Mines, Coconut Shy | Overhead tropical sun, turquoise bounce off the shallows, a red glow from the volcano. |
| 8 | Rattlebone Canyon | Dusty Rhubarb | The Eye of the Needle, Black Gold, The Spy Who Left Early, Down the Line, Below the Rim, The Big Ones, Cut Off, High Noon Tea | Late, low and red. One wall blazes, the other is violet. |
| 9 | Frostbite Sound | Doctor Brr | Breaking the Ice, Slippery Parcels, Gliders at Dawn, Cold Fleet, Showing Off, Sparks on Ice, Ten, Nine, Eight, The Cold Shoulder | A cold, low sun that never gets warm. Ice glows from inside. |
| 10 | Smogworth | Mabel Sprocket | Nuts and Bolts, Gas Mark Nine, The Transporter, A Custard Protest, The Land Battleship, Overtime, Wound Up, The Works | Brown air. The sun is a coin in the smoke and the furnaces do the real work. |
| 11 | Strudelberg | Baron Otto von Rumpelstrudel | Knock Knock, Home Fires, Mind the Steeple, Heavy Baking, The Royal Mint Sauce, City of Lights, The Upper Crust, A Bit Dry | Autumn sun straight down the avenue, copper roofs, long shade between the houses. |
| 12 | The Upper Shelf | Dowager Baroness Ottilie | Above the Weather, Best Behaviour, The Flying Pantry, Golden Boys, Off the Mantelpiece, Raining Visitors, The Full Menu, The Recipe | Above it all. Cloud light from underneath, pastel shade, nothing dirty for miles. |

Other screens: first choice, loading, title, demonstration flight, airfield, barracks (roster, sign up, records and medals, hall of fame), headquarters, hangar, flight, pause, newspaper, Options (4 tabs), key map, button map, controller test, sound test, save code, how to fly, credits.

## Cast

Four pilots, twelve rivals, Commander Marmalade, ground crew and crowds. Everyone was already a plush animal, so nobody was changed.

## Art direction

A model railway of a war: painted tin, doped canvas, brick and felt, seen through a camera close enough to blur the hills. Planes and targets get a bright rim and a thin dark edge. The countryside never does.

New in every country: a light plan (`js/gfx/light.js`), one landmark (`js/gfx/marks.js`), an airfield dressed by whoever lives there, fuller trees, reflecting water, drifting haze and a graded film curve. The three weakest countries were done twice: Mudlark (field hospital, light railway, poppies), Smogworth (terraces, gasholders, more chimneys) and the Capital (aqueduct, vineyards, summer palace).

## Menus

PlayStation 2 era, front end as a place: painted planks and signposts over the live airfield, biscuit tins for the eight pilots, a cork board for the rivals, a clipboard for orders, jam bars for sliders and a biplane for a pointer. It was picked because the original's menus were already an airfield with buildings to walk into.

## Sound

18 tunes in `js/tunes.js` for a small brass and wind band, piano, harp and percussion, played note by note on VSCO 2 Community Edition samples (CC0). Each has a calm layer and two danger layers. Version 1.0 audio is kept whole as the Classic setting (`js/classic.js`).

Measured without speakers: 75 seconds of every tune, calm and in trouble. Loudness runs from -18.2 to -12.8 LUFS, true peaks from -4.9 to -2.1 dBTP.

## Saves

Browser storage, `crumpet-squadron-beta-1`. Version 1.0 pilots are copied from `crumpet-squadron-1` the first time, and that save is only read. Save codes move pilots between browsers.

## Controls

| | Keys | Controller | Touch |
| --- | --- | --- | --- |
| Climb, dive | Up and Down, W and S | D-pad, or point the left stick | Stick |
| Faster, turn round | Left and Right, A and D | D-pad, or point the left stick | Stick |
| Guns | Space, J, Z | A, right trigger | Fire |
| Bomb | Enter, B, K, X | X, B | Bomb |
| Slow down | Shift | Left trigger, left bumper | Slow |
| Finish here | H | View | Skip |
| 1994 look | V | Y | Options |
| Pause | Esc, P | Menu | Pause |

All of them can be changed, for each controller separately.

## Settings

Graphics 32, sound 24, controls 15, comfort 9. Reset, tests and other buttons are not counted.

### Graphics

| Setting | Choices |
| --- | --- |
| Quality level | Auto, Quick, Medium, High, 4K Ultra, Custom |
| Resolution | 720p, 900p, 1080p, 1440p, 4K |
| Resolution scale | 0.5 to 2 |
| Automatic resolution | Off, On |
| Frame rate limit | None, 30, 40, 60, 90, 120 |
| Show frame rate | Off, On |
| Full screen | Off, On |
| Ask for a level at the start | Off, On |
| Smooth edges | Off, Quick, Good, Best |
| Surface detail | Small, Full |
| Surfaces at an angle | Plain, 2×, 4×, 8×, 16× |
| Sharpness | 0 to 1 |
| Grass (from the next flight) | Mown, Normal, Thick, Lush |
| Trees and rocks (from the next flight) | Few, Normal, Thick, Lush |
| Crowds and animals (from the next flight) | Few, Normal, Many |
| View distance | Near, Normal, Far |
| Shadows | Off, Small, Medium, High, Ultra |
| Shade in corners | Off, On, Fine |
| Water reflections | Sky only, Everything, Fine |
| Glow | 0 to 1.5 |
| Sunbeams | Off, On |
| Haze | Thin, Normal, Drifting |
| Tabletop focus | 0 to 1 |
| Smoke and sparks (from the next flight) | Few, Normal, Many |
| Rain, snow and sand (from the next flight) | Light, Normal, Heavy |
| Clouds (from the next flight) | Few, Normal, Many |
| Brightness | 0.6 to 1.6 |
| Contrast | 0.7 to 1.4 |
| Color strength | 0 to 1.6 |
| Dark corners | 0 to 1 |
| Film grain | 0 to 1 |
| Look | Beta, 1994 |

### Sound

| Setting | Choices |
| --- | --- |
| Everything | 0 to 1 |
| Music | 0 to 1 |
| Effects | 0 to 1 |
| Engine | 0 to 1 |
| Background | 0 to 1 |
| Voices | 0 to 1 |
| Menu sounds | 0 to 1 |
| Warnings | 0.2 to 1 |
| Mute everything | Off, On |
| Mute in the background | Off, On |
| Soundtrack | New, Classic |
| Music follows the action | Off, On |
| Music while paused | Stop, Quiet, Carry on |
| Speakers | Stereo, Mono |
| Balance | -1 to 1 |
| Stereo width | 0 to 1.5 |
| Night mode | Off, On |
| Bass | -10 to 10 |
| Treble | -10 to 10 |
| Echo | 0 to 1 |
| Subtitles | Off, On |
| Sound captions | Off, On |
| On-screen warnings | Off, On |
| Low-health alarm | Off, On |

### Controls

| Setting | Choices |
| --- | --- |
| Steering | Keyboard, Mouse |
| Steer with | Left stick, Right stick |
| Invert climb and dive | Off, On |
| Stick dead zone | 0.05 to 0.6 |
| Stick reach for full speed | 0.5 to 1 |
| Trigger point | 0.05 to 0.9 |
| Rumble | 0 to 1 |
| Button pictures | Automatic, A B X Y, Shapes, B A Y X, Keys |
| Button size | 0.7 to 1.5 |
| Button strength | 0.2 to 1 |
| Hands | Stick on the left, Stick on the right |
| Button height | 0 to 1 |
| Difficulty | Gentle, Normal, Ace |
| Hints | Off, On |
| Guns | Hold to fire, Tap on, tap off |

### Comfort

| Setting | Choices |
| --- | --- |
| Color vision | Standard, Red weak, Green weak, Blue weak |
| Color shift | 0.2 to 1.5 |
| High visibility | Off, On |
| Text size | Normal, Large, Largest |
| Dial size | 0.8 to 1.5 |
| Dials | Show, Only what matters, Hide |
| Camera shake | 0 to 1 |
| Flash strength | 0 to 1 |
| Less movement in menus | Off, On |

## The shared kit

`games/shared/` was copied from JORJ1989F05. One fix was made to this copy of `pop.js`: the dark edge round moving things was never drawn, because the size of the object was overwritten by a variable of the same name. The other shelves' copies still have the fault and were left alone.
