"""One structured-output LLM call, shared by every script (a/verify.py, b/verify_p2.py, b/fix_track.py).
Settings come from .env: LLM_MODEL (required), LLM_EFFORT (default 'medium')."""
import json, os

# Models that take the server-side refusal fallback ("default" form); Haiku has none.
FALLBACK = {'claude-fable-5-1', 'claude-opus-5-5', 'claude-opus-5', 'claude-sonnet-5-5'}


def ask(prompt, schema, max_tokens=16000):
    """Return the parsed JSON answer, with the call's model and token usage under 'usage'."""
    import anthropic
    model = os.environ['LLM_MODEL']
    kw = dict(model=model, max_tokens=max_tokens, messages=[{'role': 'user', 'content': prompt}],
              output_config={'effort': os.environ.get('LLM_EFFORT', 'medium'),
                             'format': {'type': 'json_schema', 'schema': schema}})
    client = anthropic.Anthropic()
    if model in FALLBACK:
        r = client.beta.messages.create(betas=['server-side-fallback-2026-07-01'], fallbacks='default', **kw)
    else:
        r = client.messages.create(**kw)
    if r.stop_reason in ('refusal', 'max_tokens'): raise RuntimeError(f'{model} stopped: {r.stop_reason}')
    out = json.loads(next(b.text for b in r.content if b.type == 'text'))
    u = r.usage
    out['usage'] = {'model': r.model, 'input_tokens': u.input_tokens, 'output_tokens': u.output_tokens}
    return out
