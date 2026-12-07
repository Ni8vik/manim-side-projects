import math
class basis:
      def __init__(self, value, _child=(), _op="", _label=""):
            self.value = value
            self._prev = set(_child)
            self._op = _op
            self._label = _label
            self._backward = lambda : None
            self.grad = 0
      def __add__(self, other):
            other = other if isinstance(other, basis) else basis(other)
            out = basis(self.value + other.value, (self, other), "+")
            def _backward():
                  self.grad += out.grad
                  other.grad += out.grad
            out._backward = _backward
            return out
      def __radd__(self, other):
            return self + other
      def __mul__(self, other):
            other = other if isinstance(other, basis) else basis(other)
            out = basis(self.value * other.value, (self, other), "*")
            def _backward():
                  self.grad += other.value * out.grad
                  other.grad += self.value * out.grad
            out._backward = _backward
            return out
      def __rmul__(self, other):
            return self * other
      def __pow__(self, other):
            assert isinstance(other, (int, float))
            out = basis(self.value**other, (self,), _op=f"**{other}")
            def _backward():
                  self.grad += other*(self.value ** (other-1)) * out.grad
            out._backward = _backward
            return out
      def __neg__(self):
            return -1 * self
      def __sub__(self, other):
            return self + (-other)
      def __rsub__(self, other):
            return other + (-self)
      def __truediv__(self, other):
            return self * (other**-1)
      def __rtruediv__(self, other):
            return other * (self**-1)
      def relu(self):
            x = self.value
            out = basis(max(0, x), (self,), "RELU", "activation")
            def _backward():
                  if x > 0:
                        self.grad+= out.grad
            out._backward = _backward
            return out
      def tanh(self):
            x = self.value
            out = basis((math.exp(2 * x) - 1)/ (math.exp(2 * x) + 1), (self,), "Tanh", "activation")
            def _backward():
                  self.grad += (1 - (out.value**2)) * out.grad
            out._backward = _backward
            return out
      def sigmoid(self):
            x = self.value
            out = basis(1 / (1 + math.exp(-x)), (self,), "sigmoid", "activation")
            def _backward():
                  self.grad += (out.value * (1 - out.value)) * out.grad
            out._backward = _backward
            return out
      def backward(self):
            self.grad = 1
            topo = []
            visited = set()
            def build_topo(data):
                  if data not in visited:
                        visited.add(data)
                        for child in data._prev:
                              build_topo(child)
                        topo.append(data)
            build_topo(self)
            for value in reversed(topo):
                  value._backward()
      def __repr__(self):
            return f"basis(value={self.value})"
