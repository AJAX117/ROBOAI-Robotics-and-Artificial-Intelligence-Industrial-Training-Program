"""
LLM wrapper  --  answers Question 2 (model selection).

Wraps a Hugging Face causal language model behind a small chat() API so the
rest of the codebase never touches tokenizers or generation kwargs directly.

Why Qwen2.5-1.5B-Instruct:
  * Apache-2.0 licence, so it is safe for commercial/industrial deployment.
  * Instruction-tuned, so it reliably obeys a "answer only from the context"
    system prompt instead of free-associating.
  * 1.5B parameters fits in ~6 GB RAM at float32, which means it runs on a
    plant-floor workstation with no GPU.
  * 32k context window, so several retrieved chunks fit comfortably.

Compatibility note:
  Transformers renamed the `torch_dtype` argument to `dtype` in the 4.56 ->
  5.x transition. This module detects which name the installed version wants
  so the same code runs on both.
"""

import inspect

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import config


def _dtype_kwarg():
    """Return {'dtype': ...} on transformers >= 4.56, else {'torch_dtype': ...}."""
    try:
        params = inspect.signature(AutoModelForCausalLM.from_pretrained).parameters
        if "torch_dtype" in params and "dtype" not in params:
            return "torch_dtype"
    except (TypeError, ValueError):
        pass

    # Modern transformers accepts `dtype` via **kwargs even though it is not
    # a named parameter, and warns loudly if given `torch_dtype`.
    import transformers

    major = int(transformers.__version__.split(".")[0])
    return "dtype" if major >= 5 else "torch_dtype"


class LLM:
    _instance = None

    def __init__(self, model_name=config.LLM_MODEL):
        self.model_name = model_name
        print(f"Loading LLM: {model_name}  (first run downloads weights)")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        load_kwargs = {_dtype_kwarg(): torch.float32}
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            **load_kwargs,
        )
        self.model.eval()

    # -----------------------------------------------------------------
    @classmethod
    def get(cls):
        """Process-wide singleton so the weights load only once."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # -----------------------------------------------------------------
    def chat(self, system_prompt, user_prompt,
             max_new_tokens=config.MAX_NEW_TOKENS):
        """Run one turn through the model's chat template and return text."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

        inputs = self.tokenizer(prompt, return_tensors="pt")

        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=config.TEMPERATURE,
                top_p=config.TOP_P,
                repetition_penalty=1.05,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        # Strip the prompt tokens; keep only what the model generated.
        generated = output_ids[0][inputs["input_ids"].shape[-1]:]
        return self.tokenizer.decode(generated, skip_special_tokens=True).strip()
