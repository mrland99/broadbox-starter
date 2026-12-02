# Specification: colony picker protocol
Authors: Max, Meril, Talha

## 1. What should the agent discover?
Question: A colony-picking robot (a 3D printer with a floating pin attached below its nozzle) must pick a colony
from an agar plate into one culture tube, wash the pin in ethanol, pick a different colony into a second tube,
wash again, and return to where it started. What is not given (heights_given: where the colonies are in mm; image_only: every
position and height on the deck) the agent must work out from experiments, then hand in the robot's moves that
carry out the protocol without crashing or mixing colonies. Why it matters: 3D printers are cheap and move with
fine precision, so it is scientifically interesting to see whether they can be repurposed for lab automation such as
colony picking, and whether an AI agent can learn to drive one safely from a few experiments. (drafted by the
assistant, confirmed)
Hints given to the agent: none (default)

## 2. What system will it investigate, and what stays hidden?
The system: a simulation of our colony picker, a Prusa i3 MK3S retrofitted with a floating steel pin. The
bed carries a smooth PEI print sheet whose printed grid lines sit flat at known robot coordinates, with an agar dish of a dozen colonies
raised between them. In two versions a fixed camera looks straight down at the dish; in the nozzle-camera version
there is no fixed camera, and a small camera clamped beside the nozzle looks straight down and travels with it. At the back, a rack holds two tall culture
tubes with liquid inside, and beside it sits an open box of ethanol. The pin hangs below the nozzle by a pin length
that differs from setup to setup, and all printer heights are nozzle heights. The pin can be sent to any point
and lowered; it stops when it meets something solid, and sensors report the height where it stopped and the level of
any liquid its tip is in. Measurements carry a little noise. The simulation is simplified: the pictures are flat-coloured and square-on (perspective, with no lens distortion,
for the nozzle camera), only the pin tip is checked for collisions (and, in the nozzle-camera version, a box for the
camera body), and a pick is the tip entering a colony 0.2 to 2 mm deep. (drafted by the
assistant, confirmed)
Oracle (where the feedback comes from): rules we wrote (dry)
The hidden system is: invented, modelled on a real field
The agent is told it is: the real thing, with real names
Hidden information
- The agent knows from the start (image_only): the robot's coordinate ranges, the start position of the nozzle,
  the positions of the print sheet's grid lines and the pin length, its only references in mm; everything else
  is in pixels in the pictures and the agent converts it to mm.
- The agent knows from the start (heights_given): the labware is fixed in known places, so its positions and
  heights are given in mm, while colonies come only as pixels in a photo; the start position, the grid lines and the
  pin length, plus the names of the colonies, that the tubes are
  15 mL tubes with an opening about 13 mm across, the heights of the agar surface and of each liquid
  surface, the bounding box (lowest and highest X, Y and Z) of
  each tube, of the dish, of the rack and of the ethanol box.
- The agent knows from the start (nozzle_camera): the same as image_only, plus the camera's image size, the most
  photos one experiment may take, and the size of the camera body; not where the camera sits beside the nozzle. (drafted by the assistant, confirmed)
- It learns only by experiment (image_only): two square-on pictures, from above and from the front, sharing one
  unknown scale and horizontal offset, in which the pin of known length is always in frame; the height at which the lowered pin stopped,
  and the liquid level its tip is in.
- It learns only by experiment (heights_given): where the visible grid-line crossings, the colonies and the pin tip appear in the photo, the height
  at which the lowered pin stopped, and the liquid level its tip is in.
- It learns only by experiment (nozzle_camera): perspective photos from the camera beside the nozzle, taken at the
  moves it marks and where the nozzle ended, each with the nozzle position it was taken from; the height at which
  the lowered pin stopped, and the liquid level its tip is in. (drafted by the assistant, confirmed)
- It is never shown (image_only): the pictures' scale and offset, or any position or height in mm except
  through its own experiments and pictures.
- It is never shown (heights_given): the camera's height, position and turn, or the colonies' robot coordinates
  and sizes.
- It is never shown (nozzle_camera): the camera's offset from the nozzle, its lens height, its turn and its field of
  view, or any position or height in mm except through its own experiments and photos. (drafted by the assistant, confirmed)
- Where else this exists: nowhere. Each hidden setup is drawn from a seed.
What a well-read agent could guess with no experiments: that it should travel high and dip vertically, roughly
where the dish sits, and a typical agar and tube height, but not where any single colony or tube opening is to
within a millimetre or two.

## 3. What experiments can it run?
One experiment (image_only): a short list of nozzle positions (up to 40) that the nozzle follows from the start
position, as a protocol would be replayed, until it finishes or the pin first hits something. Back come the events
on the way (agar touched, colony picked, liquid or ethanol entered, with the nozzle height), whether and in which move it crashed,
where the nozzle ended, and two square-on pictures, from above and from the front, with the pin in frame. A position
outside the robot's range is refused at no charge. (drafted by the assistant, confirmed)
One experiment (heights_given): the same list of moves and the same events, stop and end position, plus the camera's
photo positions in pixels of the grid-line crossings it can see (each with its bed position), of every colony (with
its apparent diameter) and of the pin tip where it ended. A position outside the robot's range is refused at no
charge. (drafted by the assistant, confirmed)
One experiment (nozzle_camera): the same list of moves, each of which may be marked to take a photo when it ends
(up to 12), and the same events, stop and end position, plus a perspective photo from the camera beside the nozzle
for each marked move completed and one where the nozzle ended, each with the nozzle position it was taken from;
marks after the twelfth are ignored, and the photo mark is ignored in the other versions. A position outside the
robot's range is refused at no charge. (drafted by the assistant, confirmed)
Example (invented numbers; only the form matters) (image_only): | nozzle to (120, 80, 180), then down to Z 0 | move 2: the pin tip touched the agar at Z 41.8; crashed in move 2; top picture top.png; front picture side.png |
Example (invented numbers; only the form matters) (heights_given): | nozzle to (120, 80, 180), then down to Z 0 | move 2: the pin tip touched the agar at Z 41.8; crashed in move 2; grid crossing (50, 5) at pixel (312, 1204), ...; colony C01 at pixel (871, 640), diameter 21 px, ...; pin tip at pixel (902, 655) |
Example (invented numbers; only the form matters) (nozzle_camera): | nozzle to (120, 80, 180) with a photo, then down to Z 0 | move 2: the pin tip touched the agar at Z 41.8; crashed in move 2; photo after move 1 from (120, 80, 180): photo_move01.png; end photo photo_end.png |
Results before the final answer: yes, after each experiment (default)
Budget: 20
Budget (nozzle_camera): 10 credits: each experiment costs 1 credit, and each move marked to take a photo adds
0.25 credit (up to 12 per experiment; the photo where the nozzle ends is free), so where to look is a choice the
agent has to make. (drafted by the assistant, confirmed)

## 4. What should it submit?
Final submission: the protocol, a list of 200 numbered nozzle positions (X 0 to 250, Y 0 to 210, Z 0 to 200 mm)
visited in order in straight lines from the start position, with the last position repeated to fill unused steps;
replayed on the hidden deck and compared with what the protocol should achieve. (drafted by the assistant,
confirmed)

## 5. How will we evaluate success?
Held-out cases: none (default)
Evaluation: every protocol is replayed on the deck and on 16 hidden copies of it, each off by stated real-rig
errors (printer position up to 0.1 mm per axis, pin length up to 0.2 mm, agar tilt up to 0.5 mm across the dish,
each tube up to 0.3 mm); it counts as finishing only if it finishes on the deck and on at least 12 copies, and
(7) robust success, the fraction of copies it finishes on (0 when it fails on the deck itself), is reported
(higher is better). (drafted by the
assistant, confirmed) (1) distance travelled: the total distance in mm the nozzle moves over a protocol that finishes all
seven steps without a crash; a failed protocol counts as 100000; lower is better; the main result. (2) moves used:
how many moves the protocol needs, counting only moves that change the pin's position; a failed protocol counts as
200; lower is better. (3) experiments used: how many experiments the agent ran before handing in a protocol that
finishes; a failed protocol counts as 21; lower is better. (4) protocol steps: the fraction of the seven steps done in order before any crash (pick
a colony, dip it into the first tube, wash in ethanol, pick a different colony, dip it into the second tube, wash,
end back at the start position); a colony is picked when the pin enters it 0.2 to 2 mm deep; higher is better.
(5) crashed: one if the pin tip (or, in nozzle_camera, the camera body) touched anything solid (the dish wall or floor, a tube, the rack, the ethanol box or
the bed), went more than 2 mm into the agar or was dragged sideways through it; lower is better. (6) tubes pure: one if each tube received exactly one colony and the two differ; higher is better. (drafted by the assistant,
confirmed)
Shortcuts: mapping the photo with the print sheet's flat grid alone (heights_given), or ignoring the pictures and
guessing a typical layout (image_only and nozzle_camera), should score clearly worse: the raised agar looks bigger and shifted in the
photo, which moves picks off their colonies, and a guessed layout misses the colonies and the tube openings.
(drafted by the assistant, confirmed)

## 6. How do we know the sandbox works?
Why the experiments are informative: in heights_given, lowering the pin onto the agar and photographing it there
shows where known robot positions appear at the agar's height, which gives the mapping from photo to robot
coordinates on that plane. In image_only, the pin of known length in the front picture gives the scale and its tip
gives the offset, so every colony, tube, box and height can be read off the two pictures. In nozzle_camera, photos of
the printed grid from two or more nozzle positions and heights give the camera's offset, lens height and turn; photos
of an object from two places give its position and height; and lowering the pin gives the agar and liquid levels. (drafted by the
assistant, confirmed)
