# Open technical extraction study

How reliably can small open-weight language models extract technical facts from public documents, when every answer must pass a deterministic check against the source?

- `app/run.py`: one independent job. One model reads a few documents and returns JSON.
- `app/checker.py`: no AI. Checks the format, checks that every item is present in the source text, and computes precision and recall before and after the check.
- `make_batch.py`: builds the batch. The reference comes from the manuals' own markup.
- Limits per job: 8 GB RAM, 6 GB disk, 4 hours, no network.

Documents: Godot documentation (CC BY 3.0, Juan Linietsky, Ariel Manzur and the Godot community) and Blender Manual (CC BY-SA 4.0, Blender Documentation Team). Code: MIT. Inputs, outputs and conclusions will be public. This study is separate from any commercial software.
