# From Decision to Gradient

An English-screen, manually paced Manim presentation for a 15-minute talk in Persian. Open the supplied **From-Decision-to-Gradient.html** in a browser to present the rendered version. Use the right and left arrow keys to advance and revisit steps. Press F for full screen. The MP4 plays continuously for three minutes. Animations move more slowly, and a short reading hold follows each explanation. In the interactive slides, the presenter controls any additional pause.

## Run the Python project

Use Python 3.12. On Debian/Ubuntu, install the Cairo/Pango development headers, a C compiler, pkg-config, FFmpeg and venv support first. On macOS, install Cairo, Pango, pkg-config and FFmpeg with Homebrew. On Windows, use a Python version with Manim dependency wheels or use WSL for rendering. The presentation uses Pango text throughout and does not require LaTeX.

From the extracted project directory on Linux or macOS:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
manim --disable_caching deck.py Presentation
manim-slides present --full-screen Presentation
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. The source ZIP includes the master slide manifest and clips, so the native presenter can also run immediately after installation.

### Render a chapter in isolation

```sh
manim deck.py DecisionTreeScene
manim deck.py ComputationalGraphScene
manim deck.py GradientDescentScene
manim-slides present DecisionTreeScene
```

Available previews: RoadmapScene, DecisionTreeScene, ImpurityScene, BestSplitScene, RecursiveTreeScene, TransitionScene, DerivativeScene, ComputationalGraphScene, NeuralNetworkScene, TrainingScene, GradientDescentScene, ResultsScene and FinalScene. Forward and backward share one graph in ComputationalGraphScene.

### Change quality or export

`manim.cfg` sets Cairo, 854 × 480 and 30 FPS. Render at full HD without editing the source:

```sh
manim --disable_caching -r 1920,1080 --fps 60 deck.py Presentation
manim-slides convert --one-file --offline Presentation From-Decision-to-Gradient.html
```

The offline converter downloads Reveal.js assets when building the HTML. The exported file embeds those assets and the clips. Rendering again replaces the master slide manifest with the new resolution. The continuous movie is under `media/videos/deck/`.

## How the examples are produced

- **Four questions.** The notebook's numeric classifier fits 64 random 2D coordinates. Seed 0 fixes the scatter. A minimum dot spacing keeps nearby points distinguishable. Labels come from a synthetic two-feature rule. Every displayed threshold, child region and class color is read from the fitted tree. True goes left in the tree, including for greater-than-or-equal tests. This is separate from the 20-point threshold-ranking example.
- **Impurity.** One stable grid of 32 samples runs through both pure states and the 50/50 maximum. The formulas and counts use the same integer state as the dots.
- **Backpropagation.** The displayed values and gradients come from the supplied scalar class. The graph persists as flow reverses. A shared input in `x*x` demonstrates why both contributions use `+=`.
- **Network.** The seeded XOR experiment in `experiment.py` uses the uploaded `MLP`, 2 inputs, 4 tanh hidden units, 1 linear output, 17 parameters and full-batch MSE. Training uses NumPy seed 7, learning rate 0.15 and 100 parameter updates. Epoch 0 is the untrained model. The step-by-step view uses update 2 so there is a real previous gradient to clear. The predictions are raw network outputs, and targets are signed XOR labels.
- **Training record.** Run `python experiment.py` to regenerate `training.csv`. It contains the initial observation plus all 100 post-update observations. Each row also supplies the gradient for the next update when applicable.
- **Loss landscape.** Two runs optimize the analytic surface in `experiment.py`. A continuously orbiting orthographic camera views the blue mesh from above at an angle. The projected height is compressed to keep both valleys, red markers and paths in view. Low loss appears navy and high loss appears light blue. The HUD stays fixed while the camera moves during steps and reading holds. The two wells, Gaussian hills, first-step arrows and HUD all use the same function and analytic gradient. The curve between successive iterates follows their parameter-space interpolation on the surface. The HUD reports completed iterations. The actual XOR network has 17 parameters.

## Source and design notes

`nanograd/engine.py` and `nanograd/nn.py` preserve the uploaded files byte-for-byte. The package layout resolves the original `from nanograd.engine import basis` import. `tree_source.py` extracts the notebook's code cells defining impurity, gain, split search, nodes, recursion, prediction and the `decisiontree` class. Long source excerpts are identified on screen where call signatures are simplified or a line is wrapped.

The uploaded presentation rebuilt six roadmap cards several times, recreated the computation graph, fixed the font by name, and displayed an untraceable Nanograd training result. The revised master constructs the two roadmap cards once. It uses a moving camera and reversible changes of coordinates to enter and leave chapters. Independent previews call the same chapter functions. The palette and font selection live in `theme.py`, together with the reusable code-panel component.

The Decision Tree notebook's final experiments import a separate maintained `model.py` that was absent from the archive. The notebook saved Iris metrics, but those cells could not be rerun from the supplied files. The archive contained no Nanograd training notebook or history to verify the old slide's loss values, so the deck labels the new seeded run explicitly. The notebook's historical `gini` returns 1 for an empty input. Its split search skips empty children. The presentation uses nonempty groups throughout.

## Project map

| File                                   | Role                                                                       |
| -------------------------------------- | -------------------------------------------------------------------------- |
| deck.py, studio.py, roadmap.py         | Master entry point, preview scenes, camera transitions and chapter control |
| theme.py, manim.cfg                    | Fonts, colors, code panels, axes, signals and render defaults              |
| tree_chapter.py                        | Recursive partitions, impurity, ranking and prediction                     |
| calculus.py                            | Secant slider, computational graph, local derivatives and accumulation     |
| neural.py                              | Architecture, real training loop and recorded results                      |
| optimization.py                        | 3D surface projection, optimization paths and HUD                          |
| experiment.py, verify.py, training.csv | Reproduction, numerical checks and complete training trace                 |
| speaker-notes-fa.md                    | Persian delivery prompts and timing                                        |

## Validation and delivery

The supplied master was rendered with Manim Community 0.19.0, Manim Slides 5.5.2 and Cairo. The render host selected DejaVu Sans and DejaVu Sans Mono. The master has 5,400 frames (180 seconds at 30 FPS) divided into 66 manual steps for the 15-minute delivery. The remaining time is available for narration and audience questions. The 1080p command is provided for local rendering; the supplied media is the tested 480p version.

Numerical checks cover the seeded four-question scatter, leaf membership, impurity at all 33 integer counts, all 19 candidate gains, scalar and shared-input gradients, the real weight updates, and finite-difference checks of both landscape trajectories. Representative frames were inspected. Native Qt and Chromium playback were checked for forward and backward navigation. All master slide video paths and reverse clips were checked. Classroom projector legibility and the duration of a live Persian delivery depend on the venue and presenter.
