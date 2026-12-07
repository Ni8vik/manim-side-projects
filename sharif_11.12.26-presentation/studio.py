from manim_slides import Slide
from theme import *
class Studio(Slide,MovingCameraScene):
    # Reverse each short classroom cue in one pass, including longer reading holds.
    max_duration_before_split_reverse = None
    def setup(self):
        super().setup()
        self.kept=[]
        self.footer=None
    def play(self, *animations, **options):
        # Round motion to whole frames so the pacing also scales cleanly at 60 fps.
        if "run_time" in options:
            frames = max(1, round(options["run_time"] * 1.36 * config.frame_rate))
            options["run_time"] = frames / config.frame_rate - 1e-9
        return super().play(*animations, **options)
    def pause(self):
        self.wait(.90)
        self.next_slide()
    def heading(self,chapter,heading):
        self.play(FadeIn(title(chapter,heading)),run_time=.32)
    def note(self,message,pause=True):
        new=caption(message)
        if self.footer is None:self.play(FadeIn(new),run_time=.28)
        else:self.play(ReplacementTransform(self.footer,new),run_time=.28)
        self.footer=new
        if pause:self.pause()
    def end_page(self):
        visible=[m for m in self.mobjects if m not in self.kept and m is not self.camera.frame]
        if visible:self.play(*[FadeOut(m) for m in visible],run_time=.25)
        self.footer=None
