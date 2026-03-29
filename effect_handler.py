#!/usr/bin/env python3
"""effect_handler - Algebraic effects and handlers in Python."""
import sys, json
from dataclasses import dataclass
from typing import Any, Callable

class Effect:
    def __init__(self, name, *args):
        self.name = name; self.args = args
    def __repr__(self): return f"Effect({self.name}, {self.args})"

class EffectHandler:
    _stack = []
    
    def __init__(self, handlers=None):
        self.handlers = handlers or {}
        self.log = []
    
    def handle(self, effect):
        if effect.name in self.handlers:
            result = self.handlers[effect.name](*effect.args)
            self.log.append({"effect": effect.name, "args": list(map(str, effect.args)), "result": str(result)})
            return result
        for h in reversed(EffectHandler._stack):
            if h is not self and effect.name in h.handlers:
                return h.handle(effect)
        raise RuntimeError(f"Unhandled effect: {effect.name}")
    
    def __enter__(self):
        EffectHandler._stack.append(self)
        return self
    
    def __exit__(self, *_):
        EffectHandler._stack.remove(self)

def perform(name, *args):
    effect = Effect(name, *args)
    for h in reversed(EffectHandler._stack):
        if effect.name in h.handlers:
            return h.handle(effect)
    raise RuntimeError(f"Unhandled effect: {name}")

def main():
    print("Algebraic Effects demo\n")
    
    # State effect
    state = {"value": 0}
    state_handler = EffectHandler({
        "get": lambda: state["value"],
        "put": lambda v: state.update({"value": v}) or v,
    })
    
    with state_handler:
        perform("put", 10)
        x = perform("get")
        perform("put", x + 5)
        print(f"State: {perform('get')}")
    
    # IO effect with logging
    output = []
    io_handler = EffectHandler({
        "print": lambda msg: output.append(msg) or msg,
        "read": lambda prompt: f"mock_input_for_{prompt}",
    })
    
    with io_handler:
        perform("print", "Hello from effects!")
        name = perform("read", "name")
        perform("print", f"Got: {name}")
    
    print(f"Captured output: {output}")
    
    # Exception effect
    exc_handler = EffectHandler({
        "raise": lambda msg: f"Caught: {msg}",
        "try": lambda fn: (lambda: fn())(),
    })
    
    with exc_handler:
        result = perform("raise", "something went wrong")
        print(f"Exception handled: {result}")
    
    # Nondeterminism
    results = []
    def amb_handler(*choices):
        results.extend(choices)
        return choices[0] if choices else None
    
    with EffectHandler({"choose": amb_handler}):
        v = perform("choose", 1, 2, 3)
        print(f"Chose: {v}, all options were: {results}")
    
    print(f"\nState handler log: {json.dumps(state_handler.log, indent=2)}")

if __name__ == "__main__":
    main()
