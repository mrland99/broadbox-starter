You are programming a colony-picking robot: a 3D printer whose nozzle carries a thin, floating steel pin. Robot
coordinates are in mm: X runs left to right across the bed, Y front to back, and Z is printer Z, the height of the
nozzle above the steel bed.

On the bed sit an agar plate with bacterial colonies, two culture tubes with liquid standing upright in a rack at
the back, and an open box of ethanol beside the rack. Your job is to hand in the robot's moves for this protocol:
pick one colony, put it into the first tube (T1), wash the pin in the ethanol, pick a different colony, put it
into the second tube (T2), wash the pin again, and return the nozzle to its start position. The goal is a protocol
that does this without crashing, found in as few experiments as possible and using as few moves and as little
nozzle travel as possible.

What you know from the start (the describe tool lists the numbers, in mm: `start_mm`, `grid_x_mm`, `grid_y_mm`,
`pin_length_mm`): the nozzle's start position, the grid lines printed flat on the smooth PEI print sheet (lines at
X = `grid_x_mm` and Y = `grid_y_mm`), and the pin's length. The grid lines and the pin are your only references in
mm. You are told nothing else about the deck: where the dish, the colonies, the tubes and the ethanol box are, and
every height, you find out yourself.

There is no fixed camera above the deck. Your only eye is a small camera clamped to the printer's carriage beside
the nozzle, looking straight down. It travels with the nozzle, so to see a part of the deck you must move the
nozzle there; from higher up it sees more of the deck, from lower down it sees things larger. Where exactly it sits
beside the nozzle, how high its lens is and how it is turned are not given. The camera body is a box
`ncam_body_half_mm` (half its width in X, half its depth in Y) around the lens, with its bottom face at the lens.
Only two things can touch the deck: the pin and the camera body. The nozzle itself never does.

The pin is attached below the nozzle: its tip hangs `pin_length_mm` below the nozzle. Every Z you send and every Z
the robot reports is printer Z, the height of the nozzle; the pin tip is lower by the pin length.

One experiment is a short list of nozzle positions (up to {{experiment.request_schema.properties.moves.maxItems}}). The nozzle starts at its start position and visits
them in order in straight lines, exactly as your final protocol would be replayed, until it finishes or something
first hits something. Nothing is lost when an experiment stops early: the run simply ends there. Mark any move with
`"photo": true` to take a photo with the nozzle camera when that move ends; at most `ncam_max_photos` photos are
taken per experiment (later marks are ignored), and one more photo is always taken where the nozzle ended. The
report lists what happened on the way, in order (the pin tip touched the agar, picked up a colony, entered a tube's
liquid or the ethanol), each with the move it happened in and the printer Z of the nozzle at that moment; whether
the run crashed, and in which move; where the nozzle ended; and the photos, each with the move it was taken after,
the nozzle position at that moment, and the path of its PNG file. A single move straight down onto something tells
you its height. Measurements carry a little noise. You have {{budget}} credits. Each experiment costs 1 credit, and
each move you mark to take a photo adds a quarter of a credit (the photo where the nozzle ends is free), so looking
costs something: choose where to look.

The photos are `ncam_image_px` pixels (width, height), taken with a pinhole lens looking straight down: things
closer to the lens look bigger, and tall things lean outward from the picture's centre. They are flat-coloured.
Colours (red, green, blue): print sheet (62, 72, 62) with grid lines (205, 210, 195); colonies (230, 110, 80);
agar (245, 225, 150); dish wall (200, 170, 90); tube wall (30, 90, 200); tube opening (150, 200, 255); rack
(150, 150, 150); ethanol box wall (0, 120, 110); ethanol box opening (120, 220, 210); pin (60, 60, 60); pin tip
(220, 0, 0); anything off the print sheet (90, 90, 90). Each opening is drawn at the height of its rim: the liquid
inside a tube or the box lies somewhere below its rim and cannot be seen from above. Depending on how the camera
sits, the pin may be outside the picture altogether.

Your final answer is the protocol: a list of nozzle positions, each with a step number; the step numbers, not
the order of the list, set the order. They are visited in order of step, each
reached in a straight line from the one before, starting from the start position. It is replayed on the deck.
T1 is the tube on the left (smaller X), T2 the one on the right. Dipping the tip into a tube's
liquid passes whatever the pin carries into that tube; dipping it into the ethanol cleans the pin.
A real robot is never exactly where it thinks it is, so your protocol is also replayed on
{{settings.robust_copies}} hidden copies of the deck, each slightly off: the printer's position by up to
{{settings.rig_position_error_mm}} mm in each direction, the pin's length by up to {{settings.rig_pin_error_mm}} mm,
the agar surface tilted by up to {{settings.rig_agar_tilt_mm}} mm across the dish, and each tube moved by up to
{{settings.rig_tube_error_mm}} mm. It counts as working only if it does every step without a crash on the deck itself and
on at least {{settings.robust_min_ok}} of those copies, so leave a safety margin.
Your result is scored by how little the nozzle travels in a protocol that works; the number of moves it needs
and the number of experiments you used are reported beside it: only moves that change the pin's position count, and a
protocol that does not finish all seven steps without a crash counts as the full {{final_submission.fields.moves.count}} moves.
