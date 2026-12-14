# 마케팅·광고·SNS (16개)

## 설치

**Claude Code 채팅창에 아래 한 줄을 붙여 넣습니다.**

```
https://github.com/sk01020432947-oss/claude-code-skills/blob/main/topics/marketing.md 를 읽고, 거기 적힌 스킬을 모두 ~/.claude/skills/ 에 설치해줘
```

클로드가 할 일: 아래 명령으로 이 주제의 스킬 폴더만 내려받아 `~/.claude/skills/`에 복사한다(Windows는 `%USERPROFILE%\.claude\skills\`). 같은 이름의 스킬이 이미 있으면 덮어쓰지 않는다. 끝나면 설치한 스킬 수를 알려 주고 Claude Code를 다시 시작하라고 안내한다.

```bash
rm -rf /tmp/ccs-marketing && git clone --depth 1 --filter=blob:none --sparse https://github.com/sk01020432947-oss/claude-code-skills.git /tmp/ccs-marketing && cd /tmp/ccs-marketing && git sparse-checkout set skills/article-content skills/brand-visual-generator skills/branding skills/content-strategy skills/customer-research skills/email-marketing skills/podcast-marketing skills/product-marketing skills/public-relations skills/source-to-channels skills/tiktok-captions skills/translation skills/twitter-x-posts skills/video-marketing skills/visual-content skills/weekly-content-board && mkdir -p ~/.claude/skills && cp -Rn skills/. ~/.claude/skills/; ls skills | wc -l
```

외부 오픈소스에서 온 스킬은 각 `SKILL.md`의 license·저자 표기를 따릅니다.

## 수록 스킬

| 스킬 | 기능 | 부르는 말 |
|---|---|---|
| [article-content](../skills/article-content) | When the user wants to write, generate, or create article body content—blog post body, long-form content, how-to guide, listicle. Also use w<br>사용자가 기사 본문 콘텐츠(블로그 글 본문, 장문 콘텐츠, how-to 가이드, 리스티클)를 작성·생성하려 할 때 사용. 사용자가 "write article", "article content", "blog post content", "article b | write article,·article content,·blog post content, |
| [brand-visual-generator](../skills/brand-visual-generator) | When the user wants to define, audit, or apply visual identity (typography, colors, spacing, design tokens, frontend aesthetics). Also use w<br>사용자가 시각 아이덴티티(타이포그래피, 색상, 간격, 디자인 토큰, 프런트엔드 미학)를 정의·감사·적용하려 할 때 사용. 사용자가 "brand style guide", "visual identity", "design system", "typograph | brand style guide,·visual identity,·design system, |
| [branding](../skills/branding) | When the user wants to define, audit, or apply brand strategy—purpose, values, positioning, storytelling, voice, narrative (not only visuals<br>사용자가 브랜드 전략(목적, 가치, 포지셔닝, 스토리텔링, 보이스, 내러티브 — 시각 요소만이 아님)을 정의·감사·적용하려 할 때 사용. 사용자가 "brand strategy", "brand story", "brand storytelling", "br | brand strategy,·brand story,·brand storytelling, |
| [content-strategy](../skills/content-strategy) | When the user wants to plan content, or asks which topic or piece to prioritize, what to write about, or why posts bring no customers: topic<br>사용자가 콘텐츠를 기획하거나, 어떤 주제나 글을 우선할지, 무엇에 대해 쓸지, 왜 글이 고객을 데려오지 못하는지 물을 때 사용: 토픽 클러스터, 편집 캘린더, 고객과 검색에 연결된 로드맵. 글 작성은 copywriting 참고. SEO 감사는 seo- |  |
| [customer-research](../skills/customer-research) | When the user wants to run or synthesize customer research, or asks what customer quotes, reviews, or feedback really mean, what is safe to <br>사용자가 고객 조사를 실행하거나 종합하려 할 때, 또는 고객 인용·리뷰·피드백이 실제로 무엇을 의미하는지, 무엇을 안전하게 결론 내릴 수 있는지, 다음에 무엇을 물어야 하는지 물을 때 사용: 인터뷰, 설문, 고객의 소리, 페르소나, JTBD, Redd |  |
| [email-marketing](../skills/email-marketing) | When the user wants to plan email marketing, EDM, newsletter strategy, or email deliverability. Also use when the user mentions "email marke<br>사용자가 이메일 마케팅, EDM, 뉴스레터 전략, 이메일 전달률을 기획하려 할 때 사용. 사용자가 "email marketing", "EDM", "newsletter", "SPF", "DKIM", "DMARC", "email deliverability | email marketing,·EDM,·newsletter, |
| [podcast-marketing](../skills/podcast-marketing) | When the user wants to plan, create, or market a podcast. Also use when the user mentions "podcast," "podcast strategy," "podcast SEO," "sho<br>사용자가 팟캐스트를 기획·제작·마케팅하려 할 때 사용. 사용자가 “podcast,” “podcast strategy,” “podcast SEO,” “show notes,” “podcast distribution,” “Spotify podcast,” “ | podcast,·podcast strategy,·podcast SEO, |
| [product-marketing](../skills/product-marketing) | When the user wants to create or update the product marketing context doc (.agents/product-marketing.md), or asks what belongs in it or whet<br>사용자가 제품 마케팅 컨텍스트 문서(.agents/product-marketing.md)를 만들거나 갱신하려 할 때, 또는 무엇이 들어가야 하는지나 포지셔닝·ICP가 충분히 명확한지 물을 때 사용: 제품, ICP, 포지셔닝, 경쟁사, 고객 언어, 브랜 |  |
| [public-relations](../skills/public-relations) | When the user wants to plan PR, write a press release, or manage media relations. Also use when the user mentions "public relations," "PR," <br>사용자가 PR을 기획하거나, 보도자료를 쓰거나, 언론 관계를 관리하려 할 때 사용. 사용자가 “public relations,” “PR,” “press release,” “media relations,” “news release,” “journalis | public relations,·PR,·press release, |
| [source-to-channels](../skills/source-to-channels) | 하나의 원천(YouTube URL·웹 글 URL·내 원고/설교 전사본)을 받아 브리프 1장을 만들고, 채널별 산출물(블로그·뉴스레터·스레드·링크드인·카드뉴스·썸네일·쇼츠 대본·소그룹 질문)을 기존 스킬로 병렬 생성한 뒤 검수하는 오케스트레이터. "원소 | 원소스 멀티채널·이 영상/글/설교로 콘텐츠 만들어줘·한 번에 여러 채널 |
| [tiktok-captions](../skills/tiktok-captions) | When the user wants to create TikTok video captions, scripts, or optimize for TikTok. Also use when the user mentions "TikTok post," "TikTok<br>TikTok 영상 캡션이나 대본을 만들거나 TikTok에 맞게 최적화하려 할 때 사용. "TikTok post," "TikTok caption," "TikTok video," "post to TikTok," "TikTok script," "TikTok | TikTok post,·TikTok caption,·TikTok video, |
| [translation](../skills/translation) | Translate, transcreate, review, or maintain multilingual product and marketing content, including source locking, glossary decisions, langua<br>다국어 제품·마케팅 콘텐츠를 번역, 트랜스크리에이션, 검토, 유지 관리한다. 원문 고정, 용어집 결정, 언어 스타일, 기계 보조 워크플로, 법률 콘텐츠 안전장치, QA, 원문 변경 동기화 포함. 시장 범위, 로케일 아키텍처, 출시, 운영 릴리스 계획은 |  |
| [twitter-x-posts](../skills/twitter-x-posts) | When the user wants to create X (Twitter) post copy, threads, or optimize for X platform. Also use when the user mentions "X post," "X threa<br>X(Twitter) 게시물 문구, 스레드를 만들거나 X 플랫폼에 맞게 최적화하려 할 때 사용. "X post," "X thread," "Twitter post," "Twitter thread," "tweet," "tweet copy," "thread, | X post,·X thread,·Twitter post, |
| [video-marketing](../skills/video-marketing) | When the user wants to plan video marketing, create video scripts, or optimize for short-form or long-form video. Also use when the user men<br>영상 마케팅을 기획하거나 영상 대본을 만들거나 숏폼·롱폼 영상에 맞게 최적화하려 할 때 사용. "video marketing," "video script," "short-form video," "long-form video," "TikTok scrip | video marketing,·video script,·short-form video, |
| [visual-content](../skills/visual-content) | When the user wants to plan, create, or repurpose visual content (images, infographics, social post images) across channels. Also use when t<br>여러 채널에 걸쳐 시각 콘텐츠(이미지, 인포그래픽, 소셜 게시물 이미지)를 기획·제작·재활용하려 할 때 사용. "content images," "social media images," "infographic," "visual content," "pos | content images,·social media images,·infographic, |
| [weekly-content-board](../skills/weekly-content-board) | 매주 "이번 주에 뭘 만들지"를 정하는 콘텐츠 의사결정 회의를 Workflow 도구(다이나믹 워크플로우)로 자동화해 승인 가능한 HTML 보고서를 뽑아낸다. "위클리보드", "AI 마케팅 본부", "콘텐츠 기획 회의 자동화", "이번 주 콘텐츠 뭐 만 | 이번 주에 뭘 만들지·위클리보드·AI 마케팅 본부 |
