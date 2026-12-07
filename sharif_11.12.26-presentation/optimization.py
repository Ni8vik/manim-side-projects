"""A continuously orbiting orthographic view on the master slide canvas."""
from theme import *
from experiment import LAND_RATE, landscape, trajectory
RED = "#FF454F"
RIM = "#721E32"
BLUES = ["#102855", "#21467D", "#3977B0", "#75AFE1", "#C3E5FC"]
class OrbitView(VGroup):
    """Keep world geometry and the fixed slide HUD in separate coordinate systems."""
    def __init__(self):
        super().__init__()
        self.angle = -.70
        xs = np.linspace(-1.48, 1.48, 25)
        ys = np.linspace(-1.40, 1.40, 23)
        x, y = np.meshgrid(xs, ys)
        grid = np.stack([x, y, landscape(x, y)], axis=-1)
        self.quads = np.stack([grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], axis=2).reshape(-1, 4, 3)
        self.centers = self.quads.mean(axis=1)
        self.faces = []
        for z in self.centers[:, 2]:
            level = np.clip(z / 2.55, 0, 1) * (len(BLUES) - 1)
            i = min(int(level), len(BLUES) - 2)
            color = interpolate_color(ManimColor(BLUES[i]), ManimColor(BLUES[i+1]), level-i)
            self.faces.append(VMobject(fill_color=color, fill_opacity=1,
                                       stroke_color="#294D77", stroke_width=.55))
        self.mesh = VGroup(*self.faces)
        self.base = np.array([-1.48, -1.40, 0.])
        self.ends = np.array([[1.53, -1.40, 0], [-1.48, 1.48, 0], [-1.48, -1.40, 2.4]])
        self.lines = [Line(LEFT, RIGHT, color=MUTED, stroke_width=1.5) for _ in self.ends]
        self.names = [txt(v, 21, INK) for v in ("w₁", "w₂", "L")]
        self.runs = []
        self.add(self.mesh, *self.lines, *self.names)
        self.add_updater(self.orbit)
        self.orbit(self, 0)
    def project(self, xyz):
        x, y, z = np.moveaxis(np.asarray(xyz), -1, 0)
        c, s = np.cos(self.angle), np.sin(self.angle)
        # The elevation shows the relief while keeping the mesh from folding over the paths.
        return np.stack([-2.87 + 1.72*(x*c-y*s), -.77 + .95*(x*s+y*c) + .335*z,
                         np.zeros_like(x)], axis=-1)
    def add_run(self, coordinates):
        progress = ValueTracker(0)
        trace = VMobject(stroke_color=RED, stroke_width=4.2)
        ball = VGroup(Dot(radius=.114, color=RED).set_stroke(RIM, width=1.6),
                      Dot(LEFT*.028+UP*.035, radius=.028, color="#FFB2AD"))
        self.runs.append((coordinates, progress, trace, ball))
        self.add(trace, ball)
        self.orbit(self, 0)
        return progress
    def orbit(self, _, dt):
        self.angle += .031 * dt
        projected = self.project(self.quads)
        # Each quadrilateral is four straight cubic Bézier segments in Cairo.
        ends = np.roll(projected, -1, axis=1)
        corners = projected[:, :, None, :] + (ends-projected)[:, :, None, :]*np.linspace(0,1,4)[None,None,:,None]
        for face, points in zip(self.faces, corners):
            face.points = points.reshape(16, 3)
        depth = self.centers[:, 0]*np.sin(self.angle) + self.centers[:, 1]*np.cos(self.angle)
        self.mesh.submobjects = [self.faces[i] for i in np.argsort(-depth)]
        origin = self.project(self.base)
        for line, name, end, offset in zip(self.lines, self.names, self.project(self.ends),
                                           [RIGHT*.17+UP*.12, LEFT*.25+UP*.10, UP*.19]):
            line.put_start_and_end_on(origin, end)
            name.move_to(end+offset)
        for path, progress, trace, ball in self.runs:
            t = np.clip(progress.get_value(), 0, len(path)-1)
            i = int(t)
            xy = path[i] + (t-i)*(path[min(i+1, len(path)-1)]-path[i])
            points = np.vstack([path[:i+1], xy])
            screen = self.project(np.column_stack([points, landscape(*points.T)+.025]))
            trace.set_points_as_corners(screen)
            ball.move_to(screen[-1])
def optimization(s):
    world = OrbitView()
    s.add(world)
    s.heading("Nanograd  /  optimization", "Two starts on the same loss surface")
    hud = box(4.65, 4.27, 4.1, -.28)
    s.play(FadeIn(hud), run_time=.6)
    def display(path, i, which):
        x, y = path[i]
        rows = [(which, 26, INK), (f"Iteration    {i:02} / 64", 21, INK),
                (f"Loss         {landscape(x,y):.4f}", 21, INK),
                (f"w₁           {x:+.3f}", 21, INK), (f"w₂           {y:+.3f}", 21, INK),
                (f"Step size    {LAND_RATE:.3f}", 21, MUTED)]
        return VGroup(*[txt(label, size, color, 3, 1.28-j*.55, mono=True).align_to(pt(2.12,0), LEFT)
                        for j, (label, size, color) in enumerate(rows)])
    previous = None
    for start, which in [((1.42,-.8), "Start A"), ((-1.4,1.23), "Start B")]:
        path = trajectory(start)
        progress = world.add_run(path)
        readout = display(path, 0, which)
        transition = FadeIn(readout) if previous is None else ReplacementTransform(previous, readout)
        s.play(transition, run_time=.4)
        s.note("Illustrative loss in two parameters. Each step subtracts the gradient times the step size.")
        endpoints = np.column_stack([path[:2], landscape(*path[:2].T)+.025])
        direction = always_redraw(lambda: arrow(*world.project(endpoints), color=RED))
        s.add(direction)
        s.pause()
        states = [display(path, i, which) for i in range(len(path))]
        def show_iteration(m):
            i = min(len(path)-1, int(progress.get_value()))
            if getattr(m, "iteration", None) != i:
                m.become(states[i])
                m.iteration = i
        readout.add_updater(show_iteration)
        for target, duration in [(1,.85), (12,1.65), (64,1.85)]:
            s.play(progress.animate.set_value(target), run_time=duration, rate_func=linear)
            if target == 1:
                s.remove(direction)
                s.pause()
        readout.clear_updaters()
        s.note(f"{which} settles near ({path[-1,0]:+.2f}, {path[-1,1]:+.2f}) at loss {landscape(*path[-1]):.4f}.")
        previous = readout
    s.note("The starting point can determine the valley. Gradient descent can miss the lower minimum.")
    # Fade a curtain over the still-orbiting view during the exit.
    curtain = Rectangle(width=config.frame_width+.1, height=config.frame_height+.1,
                        stroke_width=0, fill_color=BG, fill_opacity=1)
    s.play(FadeIn(curtain), run_time=.32)
    s.remove(*(m for m in list(s.mobjects) if m not in s.kept and m is not s.camera.frame))
    s.footer = None
