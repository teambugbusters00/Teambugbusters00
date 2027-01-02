# Vijay Ramdev | AI/ML Research & Software Engineering

![Vijay Ramdev — GitHub profile](./assets/hero-current.png)

<p align="center">
  <img src="./assets/profile-framed-current.png" alt="Vijay Ramdev" width="260" />
</p>

<p align="center"><b>Applied AI &amp; ML Research · Software Engineering</b><br/>Founder, <a href="https://klyrolabs.in">KLYRO Labs</a> · <a href="https://teambugbusters00.github.io/"><b>Research Portfolio ↗</b></a></p>

Vijay Ramdev (Vijay R.) is a B.Tech AI/ML student and independent developer from Jodhpur, India, building reproducible large language model (LLM) research, retrieval-augmented generation (RAG), machine learning evaluation, AI agents, voice AI, and full-stack software. Explore the research benchmarks, source code, and engineering projects below.

<p align="center">
  <a href="https://github.com/teambugbusters00"><img src="./assets/social-github.svg" alt="GitHub" height="29" /></a>
  <a href="https://www.linkedin.com/in/vijay----ramdev/"><img src="./assets/social-linkedin.svg" alt="LinkedIn" height="29" /></a>
  <a href="https://www.instagram.com/unknoww.n.n"><img src="./assets/social-instagram.svg" alt="Instagram" height="29" /></a>
  <a href="https://x.com/_x__yh_"><img src="./assets/social-x.svg" alt="X" height="29" /></a>
  <a href="https://medium.com/@Vijay-ramdev-18564f352aa6e"><img src="./assets/social-medium.svg" alt="Medium" height="29" /></a>
</p>

## AI/ML research portfolio & open-source projects

<p align="center">
  <a href="https://drive.google.com/file/d/19vZ47WgtnTYg9jZYY3JKXcF_jAE3E8hH/view?usp=drivesdk"><img src="./assets/research-cv-button.svg" alt="Research CV" width="152" /></a>
  <a href="https://drive.google.com/file/d/1UC7nLNBvXUw9tvyhVwwo3sRFYnbpMplY/view?usp=drivesdk"><img src="./assets/sde-cv-button.svg" alt="SDE CV" width="152" /></a>
</p>

Independent research, reproducible experiments and applied engineering prototypes. Results below describe the stated evaluation scope, not production performance or an affiliation with external research teams.

### LLMs, retrieval and ML evaluation

| Project | Quantified research outcome |
| :--- | :--- |
| [**LedgerLens**](https://github.com/teambugbusters00/LedgerLens-Benchmark-Data) · Financial document AI | Improved held-out gold-evidence recall@5 **80.77% → 89.14%** (+8.37 pp) on 1,147 FinQA questions with learned ranking. Separately evaluated 6,450 financial cells from 12 official Treasury reports. [Results](https://github.com/teambugbusters00/LedgerLens-Benchmark-Data/blob/main/results/finqa_retrieval.json) |
| [**Qwen Post-Training Alignment**](https://github.com/teambugbusters00/resource_limited_subprocess) · RFT / GRPO / DPO | Increased MBPP held-out pass@1 **46.2% → 50.7%** (+4.5 pp; 95% CI +1.0 to +7.8 pp) on 150 tasks by controlled LoRA RFT of Qwen2.5-1.5B; retained OOD and negative results. |
| [**TensorGrade**](https://github.com/teambugbusters00/Tensor-grade-ml-eval) · ML code evaluation | Caught **42/52** late failures at a 20% review budget on PyTorch OOD tasks using a risk ranker trained on DSCodeBench-derived execution records (24,972 candidates, 999 tasks). |
| [**VAIDH**](https://github.com/teambugbusters00/IIT-K-EXPLORAATION-LAB-ASSINMENT-) · Source-grounded legal research | Indexed 6,452 passages across 244 records; improved meeting-role macro-F1 **0.0743 → 0.7073** on 337 held-out spans using a trained MiniLM adapter. Assessment prototype, not legal advice. |
| [**AutoHF**](https://github.com/teambugbusters00/automl-pipeine) · AutoML orchestration | Built and published an autonomous dataset-discovery and ranking pipeline with multi-strategy search, model selection, bounded execution and validation. [PyPI](https://pypi.org/project/autohf/) |

### Agent reliability and controlled decision-making

| Project | Quantified research outcome |
| :--- | :--- |
| [**State-Aware Agent Reliability Harness**](https://github.com/teambugbusters00/state-aware-agent-reliability-harness) | Achieved **93.95% macro-F1** on 300 held-out synthetic tool-failure cases from 6 unseen merchant groups using a random forest and observable state traces (1,200 total cases). |
| [**PO StateGuard**](https://github.com/teambugbusters00/po-stateguard) | Improved Qwen temporal PO decisions **2/15 → 15/15**, reducing unsafe accepts **13 → 0** using revision-aware validation on controlled synthetic fixtures. |
| [**Support Policy Guard**](https://github.com/teambugbusters00/support-policy-guard-) | Evaluated a hashed TF-IDF / linear SVM intent router on **5,253 held-out** texts from 26,872 Bitext instructions across 27 intents; built versioned policy citations and simulated approval gates. |
| [**ShiftRelay Voice Agent**](https://github.com/teambugbusters00/Shramii-Voice-AI-Agent-) | Passed **38/38 backend tests** and **10/10 scenario checks** with a bounded three-agent workflow, structured validation, human handoff and isolated database adapters. [Demo](https://shramii-shiftrelay-vijay.onrender.com) |

### Systems, speech and edge-AI experiments

| Project | Quantified research outcome |
| :--- | :--- |
| [**RTL Root-Cause Localizer**](https://github.com/teambugbusters00/RTL--ROOTE-CAUSE-LOCALIZER-ISSUE) | Located **3/3** deliberately planted single faults versus **1/3** for an output-only comparator using paired SystemVerilog simulation traces. |
| [**RTL Patch Regression Gate**](https://github.com/teambugbusters00/RTL-PATCH-FIX-REGRESSION---GATE) | Verified a ready/valid buffer repair across **32/32 seeds and 8,192 scoreboard cycles** with Icarus Verilog; rejected the target-only patch. Controlled simulation, not formal verification. |
| [**Dub Sync QA**](https://github.com/teambugbusters00/dubbing-sync-qa-timings-chaker-) | Improved cue-flag agreement from **2/3 → 3/3** using Silero VAD versus an energy baseline on each of two controlled interference probes; timing triage, not lip-sync accuracy. |
| [**Voice Cart Check**](https://github.com/teambugbusters00/voice-cart-check) | Compared Whisper Tiny and Base on **40 synthetic Hindi/English audio clips**; reference-text parsing produced 19/20 correct cart outcomes, exposing the ASR gap and motivating mandatory confirmation. [Benchmark](https://github.com/teambugbusters00/voice-cart-check/blob/main/BENCHMARK.md) |
| [**Vessel Vision**](https://github.com/teambugbusters00/veseel-vison-internship-project-repo) · Research internship | Achieved **94.22% F1** on 854 held-out SIIM-ACR chest X-ray images with a DenseNet121 quality-first integration pipeline. Research prototype, not clinical validation. |

---

![About Vijay](./assets/about-life.png)

## About me

**SDE · Forward Deployed Engineering · Agentic AI · GenAI · LLMs · RAG · Full-Stack Development · Edge AI & IoT**

I am pursuing a B.Tech in Artificial Intelligence & Machine Learning at JIET Group of Institutions and building applied AI and full-stack systems.

Founder of [KLYRO Labs](https://klyrolabs.in), a technology agency focused on AI, Machine Learning and Full-Stack Development.

**Interests:** Applied AI · Generative AI · Full-Stack Systems · Cloud Infrastructure · Open Source

---

![Engineering toolbox](./assets/stack.png)

## Software engineering & AI technology stack

| Area | Technologies |
| :--- | :--- |
| **AI / ML** | Python, PyTorch, TensorFlow, scikit-learn, Keras, NumPy, Pandas, Matplotlib, Plotly, FastAPI |
| **Full stack** | JavaScript, TypeScript, React, Next.js, Node.js, Express.js, HTML5, CSS3, Bootstrap, Vite |
| **Databases** | MongoDB, MySQL, PostgreSQL, SQLite, Supabase |
| **Cloud & deployment** | Azure, Google Cloud, Firebase, Netlify, Vercel, Render |
| **DevOps** | Docker, Kubernetes, GitHub Actions |
| **Tools** | Git, GitHub, Postman, Notion, Figma, Canva |

---

![Identity dashboard](./assets/id-dashboard.png)

## GitHub contributions & engineering activity

My GitHub activity, language distribution and repository rankings are generated from GitHub data and stored directly in this repository. The [refresh workflow](https://github.com/teambugbusters00/Teambugbusters00/actions/workflows/profile.yml) runs every night at 00:00 IST (18:30 UTC), on profile source changes, and on manual demand. GitHub schedules are best effort; the last successful snapshot is retained if a refresh fails.

[![GitHub overview: contributions, stars and followers](./profile/overview.dark.png)](https://github.com/teambugbusters00)

<!-- AUTO:PUBLIC-ACTIVITY:START -->
The first public activity snapshot will appear after a successful GitHub Actions refresh.
<!-- AUTO:PUBLIC-ACTIVITY:END -->

<!-- AUTO:PUBLIC-RESEARCH:START -->
The first automated public research discovery will appear after a successful refresh.
<!-- AUTO:PUBLIC-RESEARCH:END -->

### Contribution activity and streak

![GitHub contribution activity and streaks](./profile/contributions.dark.png)

### Top languages

![Language breakdown by code size](./profile/languages.dark.png)

### Top contributed repositories

![Repositories ranked by commits over the trailing year](./profile/repositories.dark.png)

### Contribution snake

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./profile/github-snake.svg" />
  <img alt="Animated contribution snake" src="./profile/github-snake.svg" />
</picture>

For the latest native activity and achievements, visit my [GitHub profile](https://github.com/teambugbusters00). The charts above reflect the latest successful refresh.

---

![Connect with Vijay](./assets/connect.png)

## Connect

[LinkedIn](https://www.linkedin.com/in/vijay----ramdev/) ·
[Instagram](https://www.instagram.com/unknoww.n.n) ·
[X](https://x.com/_x__yh_) ·
[Medium](https://medium.com/@Vijay-ramdev-18564f352aa6e) ·
[Email](mailto:jopingvijay47@gmail.com)
