from nanograd.engine import basis
import numpy as np
#neuron
class neuron:
      def __init__(self, nin, activation="relu"):
            self.weight = [basis(np.random.uniform(-1, 1), _label="weight") for _ in range(nin)]
            self.bias = basis(np.random.uniform(-1, 1), _label="bias")
            self.activation = activation
      def __call__(self, inputs):
            output = sum(wi*xi for wi, xi in zip(self.weight, inputs))
            output += self.bias
            match self.activation:
                  case "relu":
                        return output.relu()
                  case "tanh":
                        return output.tanh()
                  case "sigmoid":
                        return output.sigmoid()
                  case None:
                        return output
            raise ValueError("activation function isn't defined")
      def parameters(self):
            return self.weight + [self.bias]
#layer
class layer:
      def __init__(self, nin, nou, activation):
            self.neurons = [neuron(nin, activation) for _ in range(nou)]
      def __call__(self, inputs):
            nout = [n(inputs) for n in self.neurons]
            return nout
      def __repr__(self):
            return f"Layer of [{', '.join(str(n) for n in self.neurons)}]"
      def parameters(self):
            params = []
            for neuron_ in self.neurons:
                  params.extend(neuron_.parameters())
            return params
#mlp
class MLP:
      def __init__(self, nin, layers, activation="relu", out_activation=None):
            layers = layers if isinstance(layers, list) else list(layers)
            self.size = [nin] + layers
            self.layers = [layer(self.size[i], self.size[i+1], out_activation if i==(len(layers)-1) else activation) for i in range(len(layers))]
      def __call__(self, inputs):
            current_value = inputs
            for value in self.layers:
                  current_value = value(current_value)
            if len(current_value) == 1:
                  return current_value[0]
            return current_value
      def __repr__(self):
            return f"MLP of [{', '.join(str(layer) for layer in self.layers)}]"
      def parameters(self):
            params = []
            for layer_ in self.layers:
                  params.extend(layer_.parameters())
            return params
      def zero_grad(self):
            for param in self.parameters():
                  param.grad = 0