# IMPROVEMENTS

Short notes where a better idea than the plan exists. Format: idea, why it helps judging, time cost, adopted or not. Both Claude sessions append here (Nikhil's session owns the file; Mukundh's session sends entries via Mukundh).

## Seed notes from planning (verify, adopt if they hold up)
- Transcribe quality risk: te-IN/ta-IN accuracy on noisy kitchen audio may be weak. Test the real clip early (by 16:45). If poor, prefer hi-IN/en-IN for the demo clip, or send the audio straight to a multimodal Bedrock model as a fallback. Why: execution score depends on a recipe that is actually good.
- Keep Step Functions STANDARD, not EXPRESS: the execution graph is the best visual proof of AWS use for the demo video.
- Pre-seed 2-3 finished recipes so the family book never looks empty and the video never waits on a slow job.
- Show the calibration moment ("thoda sa" turns into 1/4 tsp and updates across recipes) as the demo climax; it is the differentiator.
