from studio import Studio
import tree_chapter as tree
class DecisionTreeScene(Studio):
    def construct(self):tree.partition(self)
class ImpurityScene(Studio):
    def construct(self):tree.impurity(self)
class BestSplitScene(Studio):
    def construct(self):tree.splits(self)
class RecursiveTreeScene(Studio):
    def construct(self):tree.recursion(self)
    
import calculus
class DerivativeScene(Studio):
    def construct(self):calculus.derivative(self)
class ComputationalGraphScene(Studio):
    def construct(self):calculus.computational_graph(self)
    
import neural
class NeuralNetworkScene(Studio):
    def construct(self):neural.network(self)
class TrainingScene(Studio):
    def construct(self):neural.training(self)
class ResultsScene(Studio):
    def construct(self):neural.results(self)
    
import optimization
class GradientDescentScene(Studio):
    def construct(self):
        optimization.optimization(self)
    
from roadmap import Roadmap,transition
class RoadmapScene(Studio):
    def construct(self):
        road=Roadmap()
        road.open(self)
        road.enter(self,0)
class TransitionScene(Studio):
    def construct(self):
        road=Roadmap()
        self.add(road.all)
        road.enter(self,0)
        self.end_page()
        transition(self,road)
class FinalScene(Studio):
    def construct(self):
        road=Roadmap()
        self.add(road.all,*road.marks)
        road.finish(self)
        
class Presentation(Studio):
    def construct(self):
        road=Roadmap()
        road.open(self)
        tree.partition(self,road.enter(self,0))
        tree.impurity(self)
        tree.splits(self)
        tree.recursion(self)
        transition(self,road)
        calculus.derivative(self)
        calculus.computational_graph(self)
        neural.network(self)
        neural.training(self)
        optimization.optimization(self)
        neural.results(self)
        road.leave(self,1)
        road.finish(self)
        # Hold the final message for the balance of the three-minute film.
        fps = self.camera.frame_rate
        remaining = round((180 - self.renderer.time) * fps)
        if remaining > 0:
            self.wait((remaining + 1e-6) / fps, frozen_frame=True)
