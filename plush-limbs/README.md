# Plush builder

Rigged plush bodies, faces, hands, feet, wings, fins, tails and other parts for 326 animals, with 1,184 animations. Every toe, finger, claw and pad has its own joint.

| Folder or file | Use |
| --- | --- |
| `index.html` | Builder: pick, pose, recolor and save. Open it from a web server or GitHub Pages |
| `glb/` | Rigged models with Wiggle, Curl and Splay animations |
| `obj/` | The same models as OBJ in the rest pose, with vertex colors, zipped in 30 groups, plus 6 zips of bodies |
| `jpg/` | A picture of every part, and of every whole animal (`_whole`) |
| `animations.json` | The 1,184 animations |
| `manifest.json` | List of animals, parts and file names, for your own menus |
| `plush-kit.js` | One script for HTML games that use three.js |
| `godot/` | Fur shader, `plush_limb.gd` and `plush_animal.gd` for Godot 4 (tested in 4.5) |
| `textures/` | Tiling 4K fur color and normal maps |
| `scripts/` | The Python that makes every model. Start with `make.py` |

## 1,184 animations

148 moves, each in 8 moods (normal, happy, sad, angry, scared, sleepy, silly, excited). They work on every animal: a walk uses two, four, six or eight legs, and a wave uses whatever the animal has for an arm.

In an HTML game:

```js
const animations = await (await fetch('plush-limbs/animations.json')).json();
const cat = await kit.assemble('plush-limbs', entry, { animations });
cat.animate('Walk');
cat.animate('Jump, silly', { speed: 1.2, onEnd: () => cat.animate('Breathe') });
cat.animate(null);          // stop
cat.animations;             // every name
// every frame: cat.update(seconds)
```

In Godot:

```gdscript
$Plush.animate("Walk, happy")
$Plush.animation_finished.connect(func(_name): $Plush.animate("Breathe"))
$Plush.animation_names()    # every name
```

Walks and runs play on the spot, so your game moves the animal. To add a move, edit `scripts/anims.py` and run it.

| Kind | Moves |
| --- | --- |
| Getting around | Walk, Trot, Run, Gallop, Sneak, Stroll, March, Strut, Hop, Skip, Bound, Crawl, Waddle, Limp, Slide, Skid to a stop, Turn left, Turn right, Back up, Side-step left, Side-step right, Climb, Swim, Fly, Glide |
| Waiting | Breathe, Look around, Sniff the air, Shift weight, Swish tail, Twitch ears, Scratch, Stretch, Yawn, Sway, Groom, Fidget, Tap a foot, Doze off |
| Feelings | Laugh, Giggle, Cry, Gasp, Cheer, Sulk, Blush, Sigh, Shiver, Fall in love, Tantrum, Proud pose, Shrug, Think, Confused |
| Talking | Talk, Shout, Whisper, Nod yes, Shake no, Wave left, Wave right, Point, Beckon, Clap, High five, Bow, Salute, Blow a kiss, Peekaboo |
| Faces | Blink, Wink left, Wink right, Roll eyes, Side-eye, Stare, Big smile, Frown, Raise eyebrows, Wiggle eyebrows, Stick out tongue, Chew, Snarl, Squint |
| Moves | Jump, Double jump, Big leap, Land, Dodge left, Dodge right, Roll, Barrel roll, Front flip, Backflip, Spin, Duck, Dig, Push, Pull, Pick up, Throw, Catch, Balance |
| Fighting | Fight stance, Left swipe, Right swipe, Double swipe, Kick, Headbutt, Bite, Tail whip, Body slam, Block, Charge, Roar, Power up, Hit from the front, Hit from behind, Stagger, Knocked out, Get up, Victory, Defeat |
| Everyday | Eat, Drink, Sleep, Wake up, Sit down, Stand up, Lie down, Sneeze, Cough, Hiccup, Shake off |
| Dancing | Bounce, Twist, Headbang, Wiggle, Moonwalk, Robot, Disco, Ballet spin, Conga, Stomp |
| Game events | Appear, Disappear, Collect an item, Level up, Press a button |

## Whole animals in HTML games

```html
<script src="plush-limbs/plush-kit.js"></script>
<script>
  const kit = PlushKit(THREE);
  fetch('plush-limbs/manifest.json').then(r => r.json()).then(async m => {
    const cat = await kit.assemble('plush-limbs', m.animals.find(a => a.name === 'House cat'));
    scene.add(cat.group);
    cat.play('Wiggle');                                        // every frame: cat.update(seconds)
    cat.piece('Left front paw').toe('Inner toe', { curl: 40 });
    cat.body.joint('tail1', { spread: 20 });
  });
</script>
```

- `cat.pieces` lists the body and every limb. `cat.toOBJ()` saves the whole animal as posed.
- Mix animals: `kit.assemble('plush-limbs', entry, { limbs: { front: 'lion_front', back: 'mallard-duck_back' } })`.
- Faces move too: `cat.piece('Face').joint('jaw', { curl: 20 })`. `cat.blink(0.5)` half closes the eyes. Four animals have no face: jellyfish, sea sponge, sea cucumber and Tully monster.
- Faces and the newer bodies are in the `plush-parts` folder of the JORJ1989F27 repo. If you copy the kit into a game, copy that folder too and keep the same layout: `JORJ1989F28/plush-limbs` beside `JORJ1989F27/plush-parts`.

## Single limbs in HTML games

```html
<script src="plush-limbs/plush-kit.js"></script>
<script>
  const kit = PlushKit(THREE);
  kit.load('plush-limbs/glb/house-cat_front_L.glb', { fur: 16 }).then(paw => {
    scene.add(paw.group);
    paw.toe('Inner toe', { curl: 40, spread: 10 });
    paw.play('Wiggle');
    // every frame: paw.update(seconds)
  });
</script>
```

- `Object.keys(paw.groups)` lists the parts you can move.
- `paw.joint(bone, { curl, spread, twist })` moves one joint, in degrees.
- `paw.color('Fur', '#7ec8e3')` recolors a part and keeps its pattern.
- `paw.toOBJ()` returns the limb as posed, as OBJ text.
- Lower `fur` (0 to 24) for speed.

## Godot

For a whole animal, add a Node3D, attach `plush_animal.gd` and set **Animal** to a name such as `house-cat`. Copy the `glb` files from both `plush-limbs/glb` and `JORJ1989F27/plush-parts/glb` into one `glb` folder, and put `animations.json` in `res://plush-limbs/`.

For one limb: Copy `glb/` and `godot/` into your project. Add a Node3D, attach `plush_limb.gd`, and drop a `.glb` on **Model**. Then call `toe("t0", 40, 10)`, `joint("t0b", 35)` or `play("Wiggle")`.

## Joining limbs to a body

+Y is up and toes point to +Z. Each limb stores a `socket` point where it meets a body: `paw.socket` in `plush-kit.js`. Each body stores a list of `sockets`, with a position, rotation, scale and the joint to follow for every limb and the head.

## Every animal

| Animal | Parts |
| --- | --- |
| Lion | Front paw (left and right), Back paw (left and right) |
| Tiger | Front paw (left and right), Back paw (left and right) |
| Cheetah | Front paw (left and right), Back paw (left and right) |
| Snow leopard | Front paw (left and right), Back paw (left and right) |
| House cat | Front paw (left and right), Back paw (left and right) |
| Sphynx cat | Front paw (left and right), Back paw (left and right) |
| Pug | Front paw (left and right), Back paw (left and right) |
| Dachshund | Front paw (left and right), Back paw (left and right) |
| Golden retriever | Front paw (left and right), Back paw (left and right) |
| Chihuahua | Front paw (left and right), Back paw (left and right) |
| Gray wolf | Front paw (left and right), Back paw (left and right) |
| Red fox | Front paw (left and right), Back paw (left and right) |
| Fennec fox | Front paw (left and right), Back paw (left and right) |
| Coyote | Front paw (left and right), Back paw (left and right) |
| Spotted hyena | Front paw (left and right), Back paw (left and right) |
| Grizzly bear | Front paw (left and right), Back paw (left and right) |
| Polar bear | Front paw (left and right), Back paw (left and right) |
| Giant panda | Front paw (left and right), Back paw (left and right) |
| Red panda | Front paw (left and right), Foot (left and right) |
| Raccoon | Hand (left and right), Foot (left and right) |
| Skunk | Front paw (left and right), Back paw (left and right) |
| Honey badger | Front paw (left and right), Back paw (left and right) |
| Wolverine | Front paw (left and right), Back paw (left and right) |
| River otter | Hand (left and right), Foot (left and right) |
| Sea otter | Mitten hand (left and right), Flipper foot (left and right) |
| Weasel | Front paw (left and right), Back paw (left and right) |
| Ferret | Front paw (left and right), Back paw (left and right) |
| Meerkat | Front paw (left and right), Back paw (left and right) |
| Sea lion | Front flipper (left and right), Back flipper (left and right) |
| Walrus | Front flipper (left and right), Back flipper (left and right) |
| Elephant seal | Front flipper (left and right), Back flipper (left and right) |
| African elephant | Front foot (left and right), Foot (left and right) |
| Manatee | Flipper (left and right), Paddle tail |
| Aardvark | Front paw (left and right), Back paw (left and right) |
| Rhinoceros | Front foot (left and right), Foot (left and right) |
| Tapir | Front foot (left and right), Back foot (left and right) |
| Horse | Front hoof (left and right), Back hoof (left and right) |
| Donkey | Front hoof (left and right), Back hoof (left and right) |
| Zebra | Front hoof (left and right), Back hoof (left and right) |
| Cow | Front hoof (left and right), Back hoof (left and right) |
| Highland cow | Front hoof (left and right), Back hoof (left and right) |
| Bison | Front hoof (left and right), Back hoof (left and right) |
| Yak | Front hoof (left and right), Back hoof (left and right) |
| Sheep | Front hoof (left and right), Back hoof (left and right) |
| Goat | Front hoof (left and right), Back hoof (left and right) |
| Llama | Front foot (left and right), Back foot (left and right) |
| Alpaca | Front foot (left and right), Back foot (left and right) |
| Camel | Front foot (left and right), Back hoof (left and right) |
| Giraffe | Front hoof (left and right), Back hoof (left and right) |
| Okapi | Front hoof (left and right), Back hoof (left and right) |
| Moose | Front hoof (left and right), Back hoof (left and right) |
| Reindeer | Front hoof (left and right), Back hoof (left and right) |
| White-tailed deer | Front hoof (left and right), Back hoof (left and right) |
| Hippo | Front foot (left and right), Foot (left and right) |
| Pig | Front hoof (left and right), Back hoof (left and right) |
| Warthog | Front hoof (left and right), Back hoof (left and right) |
| Wildebeest | Front hoof (left and right), Back hoof (left and right) |
| Blue whale | Flipper (left and right), Tail fluke |
| Humpback whale | Flipper (left and right), Tail fluke |
| Sperm whale | Flipper (left and right), Tail fluke |
| Orca | Flipper (left and right), Tail fluke |
| Dolphin | Flipper (left and right), Tail fluke |
| Narwhal | Flipper (left and right), Tail fluke |
| Beluga whale | Flipper (left and right), Tail fluke |
| Fruit bat | Wing (left and right), Foot (left and right) |
| Vampire bat | Wing (left and right), Foot (left and right) |
| Hedgehog | Front paw (left and right), Foot (left and right) |
| Star-nosed mole | Digging hand (left and right), Foot (left and right) |
| Capybara | Hand (left and right), Foot (left and right) |
| Mouse | Hand (left and right), Foot (left and right) |
| Rat | Hand (left and right), Foot (left and right) |
| Gray squirrel | Hand (left and right), Foot (left and right) |
| Chipmunk | Hand (left and right), Foot (left and right) |
| Prairie dog | Hand (left and right), Foot (left and right) |
| Beaver | Hand (left and right), Webbed foot (left and right) |
| Porcupine | Front paw (left and right), Back paw (left and right) |
| Naked mole-rat | Hand (left and right), Foot (left and right) |
| Chinchilla | Hand (left and right), Foot (left and right) |
| Guinea pig | Hand (left and right), Foot (left and right) |
| Hamster | Hand (left and right), Foot (left and right) |
| Rabbit | Front paw (left and right), Foot (left and right) |
| Pika | Hand (left and right), Foot (left and right) |
| Chimpanzee | Hand (left and right), Foot (left and right) |
| Gorilla | Hand (left and right), Foot (left and right) |
| Orangutan | Hand (left and right), Foot (left and right) |
| Proboscis monkey | Hand (left and right), Foot (left and right) |
| Mandrill | Hand (left and right), Foot (left and right) |
| Snow monkey | Hand (left and right), Foot (left and right) |
| Golden lion tamarin | Hand (left and right), Foot (left and right) |
| Ring-tailed lemur | Hand (left and right), Foot (left and right) |
| Aye-aye | Hand (left and right), Foot (left and right) |
| Tarsier | Hand (left and right), Foot (left and right) |
| Slow loris | Hand (left and right), Foot (left and right) |
| Pangolin | Front paw (left and right), Back paw (left and right) |
| Armadillo | Front paw (left and right), Back paw (left and right) |
| Giant anteater | Front paw (left and right), Back paw (left and right) |
| Three-toed sloth | Front paw (left and right), Foot (left and right) |
| Kangaroo | Hand (left and right), Foot (left and right) |
| Koala | Hand (left and right), Foot (left and right) |
| Wombat | Front paw (left and right), Back paw (left and right) |
| Tasmanian devil | Front paw (left and right), Back paw (left and right) |
| Quokka | Hand (left and right), Foot (left and right) |
| Opossum | Hand (left and right), Foot (left and right) |
| Platypus | Webbed hand (left and right), Foot (left and right) |
| Echidna | Digging hand (left and right), Back paw (left and right) |
| Human | Hand (left and right), Foot (left and right) |
| Ostrich | Wing (left and right), Foot (left and right) |
| Emu | Tiny wing (left and right), Foot (left and right) |
| Cassowary | Tiny wing (left and right), Foot (left and right) |
| Kiwi | Foot (left and right) |
| Emperor penguin | Flipper (left and right), Foot (left and right) |
| Rockhopper penguin | Flipper (left and right), Foot (left and right) |
| Puffin | Wing (left and right), Foot (left and right) |
| Albatross | Wing (left and right), Foot (left and right) |
| Seagull | Wing (left and right), Foot (left and right) |
| Blue-footed booby | Wing (left and right), Foot (left and right) |
| Frigatebird | Wing (left and right), Foot (left and right) |
| Pelican | Wing (left and right), Foot (left and right) |
| Great blue heron | Wing (left and right), Foot (left and right) |
| Flamingo | Wing (left and right), Foot (left and right) |
| Shoebill | Wing (left and right), Foot (left and right) |
| Stork | Wing (left and right), Foot (left and right) |
| Swan | Wing (left and right), Foot (left and right) |
| Canada goose | Wing (left and right), Foot (left and right) |
| Mallard duck | Wing (left and right), Foot (left and right) |
| Mandarin duck | Wing (left and right), Foot (left and right) |
| Bald eagle | Wing (left and right), Foot (left and right) |
| Turkey vulture | Wing (left and right), Foot (left and right) |
| Harpy eagle | Wing (left and right), Foot (left and right) |
| Secretary bird | Wing (left and right), Foot (left and right) |
| Peregrine falcon | Wing (left and right), Foot (left and right) |
| Barn owl | Wing (left and right), Foot (left and right) |
| Snowy owl | Wing (left and right), Foot (left and right) |
| Burrowing owl | Wing (left and right), Foot (left and right) |
| Turkey | Wing (left and right), Foot (left and right) |
| Chicken | Wing (left and right), Foot (left and right) |
| Rooster | Wing (left and right), Foot (left and right) |
| Peacock | Wing (left and right), Foot (left and right) |
| Pigeon | Wing (left and right), Foot (left and right) |
| Kakapo | Wing (left and right), Foot (left and right) |
| Scarlet macaw | Wing (left and right), Foot (left and right) |
| Cockatoo | Wing (left and right), Foot (left and right) |
| Budgie | Wing (left and right), Foot (left and right) |
| Kea | Wing (left and right), Foot (left and right) |
| Roadrunner | Wing (left and right), Foot (left and right) |
| Potoo | Wing (left and right), Foot (left and right) |
| Hummingbird | Wing (left and right), Foot (left and right) |
| Toucan | Wing (left and right), Foot (left and right) |
| Rhinoceros hornbill | Wing (left and right), Foot (left and right) |
| Kookaburra | Wing (left and right), Foot (left and right) |
| Woodpecker | Wing (left and right), Foot (left and right) |
| Raven | Wing (left and right), Foot (left and right) |
| Northern cardinal | Wing (left and right), Foot (left and right) |
| American robin | Wing (left and right), Foot (left and right) |
| Lyrebird | Wing (left and right), Foot (left and right) |
| Bird-of-paradise | Wing (left and right), Foot (left and right) |
| House sparrow | Wing (left and right), Foot (left and right) |
| Crocodile | Hand (left and right), Foot (left and right) |
| Alligator | Hand (left and right), Foot (left and right) |
| Gharial | Hand (left and right), Foot (left and right) |
| Komodo dragon | Hand (left and right), Foot (left and right) |
| Green iguana | Hand (left and right), Foot (left and right) |
| Chameleon | Mitten hand (left and right), Mitten foot (left and right) |
| Gecko | Hand (left and right), Foot (left and right) |
| Frilled lizard | Hand (left and right), Foot (left and right) |
| Thorny devil | Hand (left and right), Foot (left and right) |
| Bearded dragon | Hand (left and right), Foot (left and right) |
| Basilisk lizard | Hand (left and right), Foot (left and right) |
| Horned lizard | Hand (left and right), Foot (left and right) |
| Tuatara | Hand (left and right), Foot (left and right) |
| Anaconda | Tail |
| King cobra | Tail |
| Rattlesnake | Tail |
| Ball python | Tail |
| Sea turtle | Flipper (left and right), Back flipper (left and right) |
| Giant tortoise | Front foot (left and right), Foot (left and right) |
| Snapping turtle | Hand (left and right), Foot (left and right) |
| Bullfrog | Hand (left and right), Foot (left and right) |
| Red-eyed tree frog | Hand (left and right), Foot (left and right) |
| Poison dart frog | Hand (left and right), Foot (left and right) |
| Cane toad | Hand (left and right), Foot (left and right) |
| Glass frog | Hand (left and right), Foot (left and right) |
| Axolotl | Hand (left and right), Foot (left and right) |
| Fire salamander | Hand (left and right), Foot (left and right) |
| Hellbender | Hand (left and right), Foot (left and right) |
| Olm | Hand (left and right), Foot (left and right) |
| Caecilian | Tail |
| Great white shark | Pectoral fin (left and right), Tail fin |
| Hammerhead shark | Pectoral fin (left and right), Tail fin |
| Whale shark | Pectoral fin (left and right), Tail fin |
| Goblin shark | Pectoral fin (left and right), Tail fin |
| Greenland shark | Pectoral fin (left and right), Tail fin |
| Manta ray | Wing fin (left and right), Whip tail |
| Stingray | Wing fin (left and right), Whip tail |
| Sawfish | Pectoral fin (left and right), Tail fin |
| Coelacanth | Arm-like fin (left and right), Three-lobed tail |
| Electric eel | Ribbon tail |
| Moray eel | Ribbon tail |
| Goldfish | Side fin (left and right), Tail fin |
| Piranha | Side fin (left and right), Tail fin |
| Catfish | Side fin (left and right), Tail fin, Whisker |
| Salmon | Side fin (left and right), Tail fin |
| Anglerfish | Side fin (left and right), Glowing lure, Tail fin |
| Seahorse | Side fin (left and right), Curly tail |
| Leafy seadragon | Leaf frond (left and right), Curly tail |
| Lionfish | Fan fin (left and right), Tail fin |
| Pufferfish | Side fin (left and right), Tail fin |
| Ocean sunfish | Tall top fin (left and right), Rudder |
| Clownfish | Side fin (left and right), Tail fin |
| Swordfish | Side fin (left and right), Crescent tail |
| Oarfish | Oar fin (left and right), Ribbon tail |
| Blobfish | Droopy fin (left and right), Tail |
| Flying fish | Side fin (left and right), Tail fin |
| Mudskipper | Arm fin (left and right), Tail fin |
| Betta fish | Side fin (left and right), Tail fin |
| Flounder | Side fin (left and right), Tail fin |
| Honey bee | Front leg (left and right), Wing (left and right) |
| Bumblebee | Front leg (left and right), Wing (left and right) |
| Wasp | Front leg (left and right), Wing (left and right) |
| Leafcutter ant | Front leg (left and right), Back leg (left and right) |
| Monarch butterfly | Front leg (left and right), Wing (left and right) |
| Caterpillar | Front leg (left and right), Stubby proleg (left and right) |
| Luna moth | Front leg (left and right), Wing (left and right) |
| Ladybug | Front leg (left and right), Wing cover (left and right) |
| Dung beetle | Front leg (left and right), Back leg (left and right) |
| Rhinoceros beetle | Front leg (left and right), Back leg (left and right) |
| Firefly | Front leg (left and right), Wing cover (left and right), Glowing tail |
| Housefly | Front leg (left and right), Wing (left and right) |
| Mosquito | Front leg (left and right), Wing (left and right) |
| Dragonfly | Front leg (left and right), Wing (left and right) |
| Cricket | Front leg (left and right), Back leg (left and right) |
| Grasshopper | Front leg (left and right), Back leg (left and right) |
| Praying mantis | Grabbing arm (left and right), Walking leg (left and right) |
| Stick insect | Front leg (left and right), Back leg (left and right) |
| Cockroach | Front leg (left and right), Back leg (left and right) |
| Termite | Front leg (left and right), Back leg (left and right) |
| Cicada | Front leg (left and right), Wing (left and right) |
| Stink bug | Front leg (left and right), Back leg (left and right) |
| Flea | Front leg (left and right), Back leg (left and right) |
| Tarantula | Front leg (left and right), Feeler (left and right) |
| Black widow | Front leg (left and right), Feeler (left and right) |
| Jumping spider | Front leg (left and right), Feeler (left and right) |
| Daddy longlegs | Front leg (left and right), Feeler (left and right) |
| Scorpion | Pincer (left and right), Walking leg (left and right), Stinger tail |
| Tick | Front leg (left and right), Back leg (left and right) |
| Dust mite | Front leg (left and right), Back leg (left and right) |
| Centipede | Front leg (left and right), Tail leg (left and right) |
| Millipede | Little leg (left and right), Rolled tail |
| Lobster | Big claw (left and right), Walking leg (left and right), Tail fan |
| Crab | Claw (left and right), Walking leg (left and right) |
| Hermit crab | Big claw (left and right), Walking leg (left and right) |
| Coconut crab | Bolt-cutter claw (left and right), Climbing leg (left and right) |
| Japanese spider crab | Long claw (left and right), Extra-long leg (left and right) |
| Mantis shrimp | Boxing club (left and right), Swimming leg (left and right), Tail fan |
| Shrimp | Front leg (left and right), Swimmeret (left and right), Tail fan |
| Krill | Front leg (left and right), Swimming leg (left and right), Tail fan |
| Barnacle | Feathery feet |
| Pill bug | Front leg (left and right), Back leg (left and right) |
| Horseshoe crab | Pincer leg (left and right), Pusher leg (left and right), Spike tail |
| Octopus | Front arm (left and right), Back arm (left and right) |
| Giant squid | Arm (left and right), Long tentacle (left and right) |
| Cuttlefish | Arm (left and right), Long tentacle (left and right), Ruffled skirt |
| Nautilus | Noodle arms |
| Vampire squid | Cloaked arm (left and right), Ear fin (left and right), Webbed cloak |
| Garden snail | Foot and eye stalks |
| Banana slug | Foot and eye stalks |
| Giant clam | Opening shell |
| Oyster | Opening shell |
| Scallop | Opening shell |
| Jellyfish | Curly tentacle, Frilly arm (left and right) |
| Portuguese man o' war | Stinging tentacle, Float crest (left and right) |
| Sea anemone | Tentacle cluster |
| Brain coral | Polyp cluster |
| Starfish | Arm |
| Sea urchin | Spine cluster |
| Sand dollar | Petal and tube feet |
| Sea cucumber | Mouth feelers, Body end with tube feet |
| Earthworm | Tail |
| Leech | Sucker end |
| Tapeworm | Ribbon tail |
| Tardigrade | Front leg (left and right), Back leg (left and right) |
| Sea sponge | Tube cluster |
| Tyrannosaurus rex | Hand (left and right), Foot (left and right) |
| Triceratops | Front foot (left and right), Back foot (left and right) |
| Velociraptor | Feathered hand (left and right), Sickle-claw foot (left and right) |
| Stegosaurus | Front foot (left and right), Back foot (left and right) |
| Brachiosaurus | Front foot (left and right), Back foot (left and right) |
| Spinosaurus | Clawed hand (left and right), Paddle foot (left and right) |
| Ankylosaurus | Front foot (left and right), Back foot (left and right) |
| Pachycephalosaurus | Hand (left and right), Foot (left and right) |
| Parasaurolophus | Mitten hand (left and right), Foot (left and right) |
| Therizinosaurus | Scissor hand (left and right), Foot (left and right) |
| Carnotaurus | Tiny hand (left and right), Foot (left and right) |
| Oviraptor | Feathered arm (left and right), Foot (left and right) |
| Archaeopteryx | Wing (left and right), Foot (left and right) |
| Pteranodon | Wing (left and right), Foot (left and right) |
| Quetzalcoatlus | Wing (left and right), Foot (left and right) |
| Elasmosaurus | Front flipper (left and right), Back flipper (left and right) |
| Mosasaurus | Flipper (left and right), Shark-like tail |
| Titanoboa | Tail |
| Dimetrodon | Hand (left and right), Foot (left and right) |
| Woolly mammoth | Front foot (left and right), Back foot (left and right) |
| Saber-toothed cat | Front paw (left and right), Back paw (left and right) |
| Giant ground sloth | Front paw (left and right), Back paw (left and right) |
| Glyptodon | Front foot (left and right), Back foot (left and right) |
| Irish elk | Front hoof (left and right), Back hoof (left and right) |
| Gigantopithecus | Hand (left and right), Foot (left and right) |
| Giant beaver | Hand (left and right), Webbed foot (left and right) |
| Terror bird | Tiny wing (left and right), Foot (left and right) |
| Giant moa | Foot (left and right) |
| Dodo | Wing (left and right), Foot (left and right) |
| Great auk | Tiny flipper (left and right), Foot (left and right) |
| Passenger pigeon | Wing (left and right), Foot (left and right) |
| Quagga | Front hoof (left and right), Back hoof (left and right) |
| Thylacine | Front paw (left and right), Back paw (left and right) |
| Steller's sea cow | Stubby flipper (left and right), Tail fluke |
| Megalodon | Pectoral fin (left and right), Tail fin |
| Dunkleosteus | Pectoral fin (left and right), Tail fin |
| Helicoprion | Pectoral fin (left and right), Tail fin |
| Trilobite | Front leg (left and right), Back leg (left and right) |
| Anomalocaris | Swim flap (left and right), Grabbing arm, Tail fan |
| Hallucigenia | Noodle leg (left and right), Back spine |
| Ammonite | Little arms |
| Meganeura | Front leg (left and right), Wing (left and right) |
| Arthropleura | Little leg (left and right), Armored tail |
| Tully monster | Claw nose, Tail fin, Eye stalk (left and right) |
