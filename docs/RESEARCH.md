# Andaaz: research notes

Status, 20 Dec 2026: the pipeline is implemented and deployed. Amazon Transcribe and Amazon Bedrock are blocked on the AWS account pending verification, so no end-to-end run on a real family video has been evaluated yet. Every result cell below is TBD.

## 1. Problem statement

A large share of Indian home cooking lives in the hands and speech of elders. The recipes were never written down, and when they are, the written form drops what makes the dish work: the size of the vessel the cook reaches for, the colour of the jaggery syrup, the smell that means the dal is ready. This is tacit knowledge in the plain sense. The cook can show it and talk around it, but cannot easily state it as numbers.

The speech itself is hard to process. Cooks talk in Telugu, Hindi, Tamil or Indian English, mix languages within a sentence, and measure with phrases such as "thoda sa" (a little), "oka ginne" (one bowl), "chutki" (a pinch) or "jab tak khushboo aaye" (until it smells right). These phrases are vague, and their meaning is specific to the speaker: one grandmother's "thoda sa" of salt is not another's. A system that converts this into "1 tsp salt" invents precision the source never had. Andaaz aims to keep the evidence, state its uncertainty, and let the family calibrate each cook's phrases once.

## 2. Related work

### Cooking video understanding and procedure grounding

YouCook2 [1] introduced procedure segmentation on 2,000 YouTube cooking videos with temporally annotated steps. Andaaz uses the same unit of output (steps with start and end times) on unscripted home video, and gets times from speech timestamps rather than a learned segment proposer.

HowTo100M [2] learned a joint text-video embedding from 136M clips of narrated instructional video, using ASR narration as weak supervision. Its observation that narration is only loosely aligned with the visible action applies directly to Andaaz, where a cook often names an ingredient before or after adding it.

CrossTask [3] learned step localisation from narration plus an ordered list of steps, sharing components across tasks. Andaaz has no step list given in advance; the model proposes the steps, and code ties each one to a transcript time.

EPIC-KITCHENS [4] recorded 55 hours of unscripted egocentric kitchen activity with dense action and object annotations. It shows that real kitchen footage is cluttered and unscripted, which is the setting Andaaz targets; Andaaz does no action recognition of its own and relies on a general multimodal model.

### Recipe generation from images

Recipe1M [5] released over one million recipes with food images and learned a shared embedding for image-recipe retrieval. Inverse Cooking [6] generated ingredients and instructions from a single food photo. Both work from the finished dish and produce a canonical recipe; Andaaz works from the cooking process and aims to record one particular cook's version, with quantities kept as ranges.

### Speech recognition for Indian languages

Whisper [7] trained on about 680,000 hours of weakly supervised multilingual audio and showed strong zero-shot robustness. FLEURS [8] provides parallel read-speech benchmarks in 102 languages, including Telugu, Hindi and Tamil. MUCS 2021 [9] set up multilingual and Hindi-English / Bengali-English code-switching ASR challenges for Indian languages. Vistaar [10] compiled 59 Indian-language ASR benchmarks across domains, fine-tuned Whisper into IndicWhisper, and reported that word error rate varies strongly by domain. Together these show that read speech benchmarks overstate accuracy on spontaneous, code-mixed, noisy audio such as a kitchen. Andaaz uses Amazon Transcribe batch jobs with te-IN, hi-IN, ta-IN or en-IN [17] because they return word-level timestamps [18] inside a managed AWS workflow; evaluating its WER on kitchen audio is part of the plan below.

### Structured output, grounding and hallucination

Ji et al. [11] survey hallucination in natural language generation and separate intrinsic errors (contradicting the source) from extrinsic ones (unsupported by the source). Andaaz's main risks are extrinsic: ingredients, amounts and times the video does not support. ALCE [12] evaluates whether model outputs cite supporting evidence and finds citation support is often incomplete. Andaaz adopts the idea of per-claim evidence, with a timestamp and frame per ingredient and step, and checks part of it in code. Willard and Louf [13] constrain decoding to a grammar so output always parses. Andaaz cannot control decoding on a hosted model, so it uses Bedrock Converse forced tool use [19] with a JSON schema and validates the result in code.

### Vague quantities

Zadeh's fuzzy sets [14] model vague categories with graded membership, and Lakoff [15] studied hedges such as "sort of" that adjust category boundaries. PRESQUE [16] showed that pragmatic reasoning improves how language models map quantifiers such as "few" and "most" to numeric ranges. Andaaz takes a simpler, per-speaker approach: a vague phrase maps to an estimated interval until the family measures it once, after which that cook's phrase maps to a single calibrated value.

## 3. Pipeline design

```mermaid
flowchart LR
  A[Browser: pick video] --> B[Extract 1 JPEG per ~5 s<br/>max 30, 640 px]
  A --> C[Presigned PUT to S3]
  B --> C
  C --> D[Step Functions Standard]
  D --> E[Transcribe batch job<br/>word timestamps]
  E --> F{Wait 5 s / poll}
  F -->|in progress| F
  F -->|done| G[Lambda build_recipe<br/>segments + frames]
  G --> H[Bedrock Converse<br/>Nova 2 Lite, forced tool]
  H --> I[Validate in code<br/>one retry on errors]
  I --> J[Lambda save_recipe]
  J --> K[(DynamoDB)]
  K --> L[Read API applies<br/>cook calibrations]
```

Frames are extracted in the browser so no video transcoding service is needed and the model receives small images. Step Functions runs the long, asynchronous Transcribe job through its AWS SDK integration [21] with a wait/poll loop, retries Lambda tasks, and writes a progress event to DynamoDB at each state so the UI can show the run live. Transcribe is used for word-level timestamps [18]; those timestamps are the only source of time in the final recipe. Words are grouped into segments, split on pauses over 1.2 s or at 12 s length. The multimodal model (Nova 2 Lite through the global cross-region inference profile [20]) receives the timestamped transcript and up to 20 time-labelled frames, so it can use visible vessels and actions where the speech is vague or misheard. Forced tool use (`toolChoice: any`) [19] makes the model return arguments for a `save_recipe` tool whose input schema is the recipe, which removes free-text parsing.

## 4. Grounding approach

Each claim in a recipe carries evidence, and the split between code and prompt matters:

| Property | Enforced by code | Requested in the prompt only |
|---|---|---|
| Ingredient time `t` and step `tStart` are real transcript times | Yes: snapped to the nearest segment start | |
| Step `tEnd` within the video | Clamped to `[tStart, duration]` | Taken from transcript |
| Frame per ingredient and step | Yes: nearest extracted frame to `t` or step midpoint | |
| Units from a fixed set (g, ml, tsp, tbsp, cup, pinch, piece, count) | Yes, else retry | |
| `low <= high`, amounts positive | Swapped if reversed; non-positive triggers retry | |
| Display text such as "about 1-2 tbsp" | Generated by code from low/high/unit | |
| Vague phrase implies `source=estimated`, `needsCalibration=true`, confidence at most medium | Yes, when `vaguePhrase` is present | Detecting the vague phrase at all |
| Range estimated from visible vessels | | Yes |
| `originalQuote` copied verbatim, not translated | | Yes (not checked against transcript) |
| Sensory cues kept | | Yes |
| No ingredients or steps absent from the video | | Yes |

Malformed output is returned to the model once as a tool error listing the problems; a second failure ends the job with a friendly message. Calibrations are stored per cook, keyed by normalised phrase plus `ingredientKey`, and applied at read time, so stored recipes are never rewritten and a new calibration updates every recipe by that cook. Two gaps are known: quotes are not string-matched against the transcript, and snapping guarantees a real timestamp but not the correct one.

## 5. Evaluation plan

Data: 3 to 5 family videos (target at least one each in Telugu, Hindi and Tamil), 5 to 20 minutes each. For each, one team member writes a reference recipe while watching: ingredient list, ordered steps, the time each ingredient is added and each step begins, and the vague phrases used. Where possible the cook's actual amounts are weighed or measured during filming. A reference transcript for 2 to 3 minutes per video allows a WER estimate.

Procedure: run each video through the deployed pipeline once at temperature 0; score against the reference by hand using the rules below; then add calibrations for the measured phrases and re-score quantity coverage.

| Metric | How it is measured | Result |
|---|---|---|
| Ingredient precision / recall | Match predicted vs reference ingredients by name or key; P = matched / predicted, R = matched / reference | TBD |
| Step coverage | Fraction of reference steps covered by at least one predicted step | TBD |
| Step order | Kendall tau between predicted and reference order of matched steps | TBD |
| Timestamp grounding | Share of ingredient and step times within N = 5 s (one frame interval) and 15 s of the reference moment | TBD |
| Frame relevance | Share of linked frames that show the ingredient or action (manual yes/no) | TBD |
| Quantity range coverage | Share of measured amounts that fall inside the predicted [low, high] | TBD |
| Range width | Median high/low ratio for estimated quantities | TBD |
| Calibration effect | Absolute error vs measured amount before and after calibration | TBD |
| Hallucination rate | Predicted ingredients or steps with no support in audio or frames, per recipe | TBD |
| Quote fidelity | Share of `originalQuote` values found (fuzzy match) in the Transcribe output | TBD |
| Vague phrase detection | Recall of reference vague phrases captured as `vaguePhrase` | TBD |
| Transcribe WER (per language) | WER on the hand-transcribed excerpt | TBD |
| Latency | Upload complete to recipe saved, from Step Functions execution history | TBD |
| Cost per recipe | Transcribe minutes plus Bedrock input/output tokens at list price | TBD |

With 3 to 5 videos these numbers describe this prototype and are not statistically general.

## 6. Limitations and risks

- ASR quality: Telugu and Tamil spontaneous speech over pressure cookers and exhaust fans is likely to have high WER [10]; misheard ingredient names reach the model.
- Code-mixing: one language code is set per job, and mixed English or Hindi words may be misrecognised [9].
- Narration and action are loosely aligned [2]; a time snapped to the nearest segment can point to the mention, not the addition.
- Frames every ~5 s, and at most 20 sent to the model, can miss quick additions such as a pinch of salt.
- Vessel-size estimates from a 640 px frame are rough, and nothing in code checks them.
- Calibration assumes a cook uses a phrase consistently for a given ingredient; it does not model dish- or batch-dependent use.
- Privacy: family videos and faces are stored in S3. There is no login; the family code acts as a shared secret, so anyone holding it can read the book.
- Cost and limits: Transcribe and Bedrock are billed per minute and per token; large uploads or abuse are not rate-limited beyond basic API limits.
- iPhone `.mov` (HEVC) files may not decode in every browser for frame extraction.
- Single model dependency: prompt and schema are tuned for Nova 2 Lite; another model may need retuning, and model access in the account is itself the current blocker.

## 7. References

1. L. Zhou, C. Xu, J. J. Corso. Towards Automatic Learning of Procedures from Web Instructional Videos. AAAI 2018. https://arxiv.org/abs/1703.09788 (DOI 10.1609/aaai.v32i1.12342)
2. A. Miech, D. Zhukov, J.-B. Alayrac, M. Tapaswi, I. Laptev, J. Sivic. HowTo100M: Learning a Text-Video Embedding by Watching Hundred Million Narrated Video Clips. ICCV 2019. https://arxiv.org/abs/1906.03327
3. D. Zhukov, J.-B. Alayrac, R. G. Cinbis, D. Fouhey, I. Laptev, J. Sivic. Cross-task Weakly Supervised Learning from Instructional Videos. CVPR 2019. https://arxiv.org/abs/1903.08225
4. D. Damen, H. Doughty, G. M. Farinella, S. Fidler, A. Furnari, E. Kazakos, D. Moltisanti, J. Munro, T. Perrett, W. Price, M. Wray. Scaling Egocentric Vision: The EPIC-KITCHENS Dataset. ECCV 2018. https://arxiv.org/abs/1804.02748
5. A. Salvador, N. Hynes, Y. Aytar, J. Marin, F. Ofli, I. Weber, A. Torralba. Learning Cross-Modal Embeddings for Cooking Recipes and Food Images. CVPR 2017. https://openaccess.thecvf.com/content_cvpr_2017/html/Salvador_Learning_Cross-Modal_Embeddings_CVPR_2017_paper.html
6. A. Salvador, M. Drozdzal, X. Giro-i-Nieto, A. Romero. Inverse Cooking: Recipe Generation from Food Images. CVPR 2019. https://arxiv.org/abs/1812.06164
7. A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, I. Sutskever. Robust Speech Recognition via Large-Scale Weak Supervision. ICML 2023, PMLR 202. https://proceedings.mlr.press/v202/radford23a.html
8. A. Conneau, M. Ma, S. Khanuja, Y. Zhang, V. Axelrod, S. Dalmia, J. Riesa, C. Rivera, A. Bapna. FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech. IEEE SLT 2022. https://arxiv.org/abs/2205.12446
9. A. Diwan et al. MUCS 2021: Multilingual and Code-Switching ASR Challenges for Low Resource Indian Languages. Interspeech 2021. https://doi.org/10.21437/Interspeech.2021-1339
10. K. S. Bhogale, S. Sundaresan, A. Raman, T. Javed, M. M. Khapra, P. Kumar. Vistaar: Diverse Benchmarks and Training Sets for Indian Language ASR. Interspeech 2023. https://arxiv.org/abs/2305.15386
11. Z. Ji et al. Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 55(12), 2023. https://doi.org/10.1145/3571730 (preprint https://arxiv.org/abs/2202.03629)
12. T. Gao, H. Yen, J. Yu, D. Chen. Enabling Large Language Models to Generate Text with Citations. EMNLP 2023. https://aclanthology.org/2023.emnlp-main.398
13. B. T. Willard, R. Louf. Efficient Guided Generation for Large Language Models. arXiv preprint, 2023. https://arxiv.org/abs/2307.09702
14. L. A. Zadeh. Fuzzy Sets. Information and Control 8(3):338-353, 1965. https://doi.org/10.1016/S0019-9958(65)90241-X
15. G. Lakoff. Hedges: A Study in Meaning Criteria and the Logic of Fuzzy Concepts. Journal of Philosophical Logic 2(4):458-508, 1973. https://doi.org/10.1007/BF00262952
16. Y. Li, R. Menon, S. Ghosh, S. Srivastava. Pragmatic Reasoning Unlocks Quantifier Semantics for Foundation Models. EMNLP 2023. https://aclanthology.org/2023.emnlp-main.38
17. AWS. Amazon Transcribe Developer Guide: Supported languages and language-specific features. https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html
18. AWS. Amazon Transcribe Developer Guide: Data input and output. https://docs.aws.amazon.com/transcribe/latest/dg/how-input.html
19. AWS. Amazon Bedrock API Reference: ToolChoice (Converse). https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_ToolChoice.html
20. AWS. Amazon Bedrock User Guide: Nova 2 Lite model card. https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-2-lite.html
21. AWS. AWS Step Functions Developer Guide: AWS SDK service integrations. https://docs.aws.amazon.com/step-functions/latest/dg/supported-services-awssdk.html
