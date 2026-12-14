# "Sonho adiado: 50 casas no papel" — vídeo 30 s (1080×1920)

Narração: voz "Dyego Notícias" (ElevenLabs), com legendas sincronizadas palavra a palavra.
Trilha: instrumental gerada no ElevenLabs Music, com ducking sob a voz + efeitos de transição.

| Tempo | Cena | Narração |
|---|---|---|
| 0–7,9 s | Foto da casa em cartão + fundo desfocado · selo NOVEMBRO 2024 · contador **50 CASAS** · selo Minha Casa, Minha Vida | "Em novembro de 2024, a Prefeitura de Rurópolis anunciou cinquenta casas do Minha Casa, Minha Vida." |
| 7,9–13,5 s | Linha do tempo NOV 2024 → DEZ 2026 · cartão "O que diz o Diário Oficial" (04/12/2026, Vitória Resíduos Sólidos Ltda., encerramento consensual) · carimbo **RESCINDIDO** com impacto | "Mais de dois anos depois, o Diário Oficial publicou a rescisão do contrato de construção." |
| 13,5–20,7 s | Cartões ✕ Sem execução / Sem pagamentos / Sem indenização · contador **R$ 4.811.100,00** riscado · selo CANCELADO | "Sem execução. Sem pagamentos. O saldo de quatro milhões, oitocentos e onze mil reais foi cancelado." |
| 20,7–23,4 s | Zoom no satélite até o alfinete pulsando · miniatura do PROJETO · **NENHUMA CASA** | "No terreno previsto, nenhuma casa." |
| 23,4–27,2 s | Cartões de pergunta + ressalva (rescisão não comprova cancelamento do projeto nem perda dos recursos federais) | "Por que o contrato terminou? Quando as famílias terão uma resposta?" |
| 27,2–30 s | SONHO ADIADO · 50 CASAS SEGUEM NO PAPEL · cartão de perfil com animação de toque em "Seguir" → "Seguindo ✓" | "Siga o Rurópolis Notícias." |

## Como regerar
Pasta `projeto/`: `page.html` (cenas + tempos das palavras), `render.js` (Playwright → MP4 sem som),
`narracao.mp3` e `trilha.mp3`. `node render.js video.mp4` e depois mixar o áudio com ffmpeg.
