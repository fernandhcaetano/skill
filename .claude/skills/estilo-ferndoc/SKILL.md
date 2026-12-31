---
name: estilo-ferndoc
description: "Estilo ferndoc" — edita os vídeos do TikTok PESSOAL do Fernando (@ferndoc), inclusive quando a gravação vem em várias partes (celular descarregou, várias tomadas). Decupagem completa antes de editar (repetições, melhor tomada, assuntos repetidos entre partes), cortes secos sem pausas de "pensando", sem zoom na cara, gancho grande só no começo (Archivo Black) e rótulos pequenos (Bricolage), tudo em branco. Use quando ele mandar vídeo(s) brutos para o TikTok pessoal / ferndoc.
---

# Estilo ferndoc (TikTok pessoal)

Guia completo, referências e histórico das decisões: `estilo-pessoal.md` (leia a seção 6 antes de começar).
Ferramentas: `scripts/ferndoc/decupar.py`, `scripts/ferndoc/montar.py`, `scripts/ferndoc/lettering.py` (fontes em `scripts/ferndoc/fonts/`).
Pré-requisito numa sessão nova: `pip install faster-whisper` (modelo baixa do huggingface.co).

## Regra de ouro
**Profissional, no nível das referências.** E **nada de renderizar antes de bater a decupagem com ele** ("não fique fazendo o vídeo, vamos bater tudo antes").
Prévias em foto (quadros) são bem-vindas; vídeo só depois da aprovação.

## 0. Receber os brutos
- Vêm do Drive (pasta ou arquivos). Baixe cada um com
  `curl -L -o raw/ferndoc/parteN.mov "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
- **Várias partes = mesma gravação** (ex.: o celular descarregou 2× → 3 vídeos). Ordene pelo horário de gravação
  (`ffprobe -show_entries format_tags=creation_time`) e confirme a ordem com ele se houver dúvida.
- Prancha de quadros de cada parte (`ffmpeg -vf fps=1/3,scale=150:-1,tile=...`) para ver enquadramento, luz e cenário.

## 1. Decupar (o passo mais importante)
`python3 -I scripts/ferndoc/decupar.py raw/ferndoc/parte1.mov raw/ferndoc/parte2.mov ...`
→ `raw/ferndoc/chunks.txt`: trechos de fala `parte.trecho [ini-fim] texto` (divididos nas pausas, com limiar adaptado ao ruído do ambiente;
cada trecho transcrito isolado para que repetições não sejam "limpas") + seção **FRASES REPETIDAS** agrupando a mesma frase dita mais de uma vez.

Leia TUDO e monte um **relatório de decupagem** para ele, antes de qualquer render:
1. **Repetições / novas tentativas**: em cada grupo, escolha a melhor tomada — completa, sem tropeço, com mais energia e boa dicção.
   Na dúvida, a última completa. Diga qual ficou e por quê.
2. **Assunto repetido entre partes**: depois de cada recomeço (bateria), ele tende a reintroduzir o tema ou repetir uma explicação.
   Mantenha uma só vez, no lugar que faz mais sentido na história.
3. **Pausas de "pensando"**, "é…", "hum", "tipo", respirações longas, falsas largadas: tudo sai (corte seco). Não pode sobrar espaço sem fala.
4. **Estrutura**: o vídeo tem que abrir com o gancho nos primeiros 1–3 s (se a melhor frase de gancho estiver no meio, traga para o começo),
   seguir uma linha clara e fechar com CTA/fecho curto. Aponte o que **dá para melhorar** (gancho fraco, trecho longo demais,
   informação que falta, ordem melhor) — como um editor, não só um cortador.
5. Liste nomes próprios/palavras duvidosas da transcrição para ele confirmar (ex.: "Linha Amarela", "pedágio", "Sodexo?").

Formato do relatório: tabela curta "fica / sai / por quê" + duração estimada + sugestões. Espere o OK.

## 2. Montar (só depois do OK)
1. Escreva `raw/ferndoc/corte.json` com os trechos na ordem final (ajustes finos com `ini`/`fim` em segundos da fonte;
   use os tempos das palavras em `raw/ferndoc/chunks.json`). O script encaixa cada corte no ponto mais silencioso (±120 ms),
   aplica micro-fades, tonemap HDR→SDR quando precisa e **SEM zoom na cara** (14/12: "não ficar fazendo essas aproximações de cara" — todo corte com "zoom": 1.0, inclusive para esconder alguém no quadro: aí congelar o último quadro ou cortar antes). EXCEÇÃO (18/12, Shein): quando ele gravou LONGE (corpo inteiro pequeno), aproximar a parte toda com zoom fixo ~1.3 ("pode me aproximar … fiquei um pouco longe") — mesmo zoom em todos os cortes da parte, nunca alternando.
2. Rode sem lettering primeiro para gerar `raw/ferndoc/palavras_final.json` (palavras no tempo final) — ou calcule pelos trechos.
3. Escreva `raw/ferndoc/lettering.json` (formato no topo de `lettering.py`) e rode:
   `python3 -I scripts/ferndoc/montar.py raw/ferndoc/corte.json out/ferndoc_vN.mp4 raw/ferndoc/parte1.mov ...`
   Áudio sai em −14 LUFS (highpass 80 Hz + compressor 3:1).

## 3. Lettering (decisões dele, 06/11/2026)
- **Tudo branco** `#FFFFFF`, sombra suave, sem caixa de fundo, sem contorno. Sem cor de destaque.
- **Gancho (só nos primeiros segundos)**: frase de apoio em **Bricolage Grotesque 500** minúscula (~54 px) + palavras-chave em
  **Archivo Black** CAIXA ALTA (~112 px), entrando palavra por palavra no tempo da fala. **Letra grande só aqui.**
- **Resto do vídeo**: só **rótulos pequenos** em Bricolage minúscula: lugar, preço, item, reação ("(fiz errado)"), frase-chave curta.
  1–2 linhas, poucos (um a cada ~4–6 s no máximo), sem legenda corrida (legenda palavra a palavra ainda em aberto — pergunte).
- Posição: espaço vazio, **nunca sobre o rosto**; fora das zonas de UI do TikTok (topo < 150 px, base > ~1550 px, lateral direita ~120 px).
  Confira em quadros reais de cada trecho antes do render final.

## 4. Cenário e gravação
Estático: parede de **madeira clara** + **cortina preta** (foto em `estilo-pessoal.md`). Texto deve cair sobre a cortina ou sobre ele, não na madeira
(perde contraste). Sugestões já dadas: quina na diagonal (madeira só em ~1/3 lateral), luz quente rasante na cortina, objeto-assinatura no quadro.

## 5. Som
- **Efeitos sonoros: do CapCut/TikTok**, gravados por ele **uma única vez** (gravação de tela do CapCut tocando as prévias; pasta
  "Efeito Sonoros" dentro da pasta dos vídeos no Drive). Recortar cada som e **versionar no repo** em `public/sfx/ferndoc/<categoria>/<nome>.wav`
  + `public/sfx/ferndoc/catalogo.md` (nome no CapCut, categoria, duração, uso). Ele não vai gravar de novo: nunca apagar esse banco.
  **Nunca sintetizados** (soaram artificiais).
- **O banco é um cardápio, não uma lista para usar tudo.** Cada som tem uma função, como nas referências estudadas:
  | Som | Quando usar |
  |---|---|
  | Teclado/digitação | texto sendo **digitado** na tela (letra por letra) — o som acompanha a animação |
  | Clique (mouse) | algo **aparece** na tela: foto, imagem, cartela, rótulo importante; ou **troca de vídeo/cena** marcante |
  | Whoosh/transição | troca de assunto/bloco, entrada de cartela em tela cheia (não em todo corte) |
  | Pop | entrada pontual de um elemento pequeno (sticker, emoji, número) |
  | Ding/brilho | revelação, preço, "olha isso" |
  | Boom/impacto grave | gancho forte ou virada (no máx. 1 por vídeo) |
  Som sempre **motivado por algo que acontece na imagem**. Cortes comuns de fala (jump cuts) ficam **sem** som. Voz sempre na frente
  (efeitos ~8–12 dB abaixo do pico da voz). Liste no relatório de decupagem onde cada efeito vai entrar.
- Música de fundo: decidir depois (ainda não).

## 6. Revisar e entregar
Quadros de conferência (gancho, cada rótulo, cortes com zoom), duração, loudness (`-af ebur128` → I ≈ −14 LUFS), sincronia labial nos cortes.
Envie o vídeo + a lista do que foi cortado. Registre aqui ou em `estilo-pessoal.md` tudo que ele aprovar ou corrigir.
SEMPRE mandar junto com cada vídeo entregue a legenda do post do TikTok (curta, sem emoji) + 5 hashtags (pedido 30/12).

## Aprendizados
- **Sem vazio de fala (12/12)**: depois de montar, medir os silêncios do vídeo FINAL (energia) e não deixar pausa > ~0,4 s
  entre frases (corte em pausa > 0,3 s, pontas 0,05/0,1); mordida/ação silenciosa sem fala também sai. Gancho só com a
  frase de impacto uma vez ("Gente, é muito bom!").
- **Sobreposição/B-roll (12/12)**: vídeos de sobreposição em tela cheia SEMPRE com volume 0 (só a voz dele);
  tonemap igual ao principal, 1,4 s cada no momento em que ele fala do lugar; preço/cardápio pode ir em super câmera lenta
  curta (0,45 s de origem → 1,8 s, minterpolate blend) pra não ficar mexendo. Gancho = reação ao produto repetida no começo.
- **Finalização (11/12)**: NUNCA cortar o fechamento dele ("é isso… espero que…", "fui") — ele cobra.
- **Review 3 perfumes WePink (10/12)**: abrir com o produto/caixa (não com reação de outra parte). Corte "meio estranho"
  quando se parte pausa curta dentro da frase: só cortar pausa > 0,7 s; pontas 0,08 s antes / 0,2 s depois. Tropeço
  ("ele é o… fica") cortado inteiro e testado no áudio antes.
- **Camisa Farm (22/12)**: quando ele está longe vestindo a roupa, NÃO deixar zoom o tempo todo: primeiro corpo inteiro
  (depois de vestir), aí aproximações CURTAS (1.3, ~3–5 s, 2–3 vezes no vídeo) e volta ao normal. Zoom com `"cy": 0` no
  corte (recorte ancorado no topo) para não cortar a cabeça quando ele chega perto. Grafia "Farm".
- **Misci (23/12)**: a marca é escrita "Misci" (whisper ouve "Missy"; o saco da roupa mostra "misci"). Bota "da Pace".
- **Zara compras (31/12)**: NÃO usar mais zoom/aproximação nenhuma ("melhor não ter mais esse jogo de aproximação" — zoom no rosto enquanto ele fala da calça/sapato é errado). Gancho: não cortar tropeço no meio da frase de entrada e nunca comer o fim ("pra vocês"). Trechos parados sem fala (ex.: andar depois de falar da calça) saem. Rever o vídeo INTEIRO antes de entregar. Vídeo fora da pasta: pedir pra mover/compartilhar.
- **Salomon (24/12)**: PNG sem fundo de produto BRANCO (ex.: Adidas Samba) — o rembg apaga partes brancas do produto (entre as listras, bico). Sempre preencher os buracos internos da máscara (binary_fill_holes + interior 100% opaco, cor da foto original) e conferir sobre fundo magenta. Na abertura com várias marcas: PNGs pequenos lado a lado aparecendo em sequência da esquerda p/ direita (cards.py "xc"), deixando espaço pro lettering que ele faz depois. Grafia "Salomon", "Onitsuka Tiger", "Gorpcore", "XT-6".
- **WePink Lion Noir (30/12)**: quando ele diz "vou botar aqui os que eu recompraria e os que não recompraria", entram os frascos em PNG SEM FUNDO direto sobre o vídeo (v1 com cartão branco foi recusado: "quero .png no fundo do vídeo mesmo"), na metade de baixo (rosto livre), títulos/nomes com sombra, legenda some enquanto aparecem (raw/ferndoc/projetos/wepink_lion/card/png1-2): coluna verde "RECOMPRARIA" aparece na palavra "recompraria", coluna vermelha "NÃO RECOMPRARIA" entra no "não recompraria" (clique em cada). Frascos recortados com rembg isnet-general-use em out/wepink_png2. Grafias: Heaven Blue, Bourbon (whisper: "Borbon"), Lion Blanc ("Lion Brand/Blank"), Lion Noir, Martin Magnetic. Export de ~107 s em 2 passes leva >10 min: rodar em background com timeout longo.
- **Onigiri Gokei (24/12)**: grafia "Gokei" (adesivo da sacola). Quando outra pessoa (irmão) também prova, a parte dela entra DEPOIS da parte dele e ANTES da finalização dele. Fotos de outro projeto deixadas na pasta não entram no vídeo atual.
- **Shein camisa (18/12)**: grafia "boxy" (B-O-X-Y), não "box". Spoiler de 1,4 s no começo (ele já com o look, sem fala) foi pedido "só dessa vez".
- **Doce Aquarella (09/12)**: corte começa JÁ na fala — no máx. 0,04 s antes da 1ª sílaba e ~0,15 s depois da última
  (0,18/0,22 deixava ele "calado e depois começa a falar"). Fotos/vídeos citados: `scripts/ferndoc/cards.py` (cartão menor,
  pop + clique, ~1 s; vídeo só 1,5 s), entre o queixo e a legenda (yc ~1100); texto de foto apagado com cv2.inpaint.
  Horário falado "cinco horas" = escrever "17 horas" na legenda.
- **Look jaqueta (06/12)**: a volta inteira do começo é lenta demais — cortar no meio (perto ~0,7 s → já lá atrás ~0,85 s).
  Final: depois do close do acessório, VOLTAR pra trás (pode repetir trecho da volta) e fechar numa pose de corpo inteiro.
- **Legenda falada (05/12, review WePink)**: `scripts/ferndoc/legenda.py` — TikTok Sans REGULAR (Classic normal, não bold),
  42 px, UMA linha (≤ 6 palavras, quebra em vírgula), branca com sombra; posição aprovada y_centro = 1400 (1230 ficou alto:
  "descer mais"). Palavras do whisper medium no vídeo FINAL + correcoes.json para marcas.
- **Look do dia dinâmico (04/12, sem fala, 3 tomadas no corredor)**: referência dele = jump cuts a cada ~0,35 s (25 cortes em
  11 s), câmera fixa, corpo inteiro, SEM andar pra frente/trás e SEM zoom nenhum (zoom 1.0: o zoom 1.15 cortava o tênis — "precisa aparecer bem o tênis", 05/12); estrutura aprovada:
  volta no começo → poses de ~0,75 s cortadas no movimento → close de detalhe (relógio/óculos) no fim, total 12–13 s. Nada de pose com
  braço levantado (mostra a barriga). Alternar as tomadas; achar poses com folha de contatos a 4 fps + diferença de quadros.
  Saída muda (anullsrc) para ele pôr música no TikTok.
- **Case microfone v2 → "ficou péssimo" (23/11)**: cortes no meio da fala ficaram secos e comeram sílabas porque o
  `snap` do montar.py move cada ponta até 0,12 s. Corte milimétrico = `"snap": 0` no corte.json + pontas escolhidas à mão na
  energia a 5 ms, mantendo a pausa natural antes do erro; poucos cortes (trechos longos e contínuos). Só cortar tropeço quando
  transcrição e energia concordam. ENTREGA (corrigido): preview do vídeo no chat (SendUserFile display render) + UM link da página de download. Nada além disso.
  Método v4 aprovado para testar: mapear a fala em pedaços (energia 5 ms, pausas < 0,15 s fundidas), manter trechos longos
  contínuos com as pausas naturais (só encurtar pausa > 0,7 s para ~0,4 s), micro-cortes de tropeço SEM troca de zoom
  ("zoom" fixo no corte), zoom alternado só onde sai conteúdo.
- **Case microfone (23/11)**: ele quer tropeços cortados "milimetricamente" (ex.: "os dois ada- adaptadores", "e não, não
  consegue", "esse... esse microfone"). Achar com whisper medium + word_timestamps + energia a 10 ms (sílaba solta entre
  dois vales), testar o corte concatenando só o áudio dos trechos e transcrevendo (scratchpad teste_corte.py) ANTES de renderizar.
  Entrega: página de download (artifact com capability downloads, vídeo em partes de 14 MB) porque o app não mostra a seta.
- **Look Eleninha (22/11, montando look em casa, sem lettering)**: `apertar.py` comeu frases inteiras mesmo em casa
  (piso de ruído do quarto alto). Alternativa usada: partir os trechos pelos tempos das palavras (gap > 0,75 s → corta,
  folga 0,14 antes / 0,32 depois) e depois conferir com silencedetect/energia. Trechos sem fala de AÇÃO (olhar no espelho,
  close no relógio) entram à mão, 1,5–2,5 s. Sempre checar se falta IMG_ na sequência (faltava o 6820) antes de propor.
- **Nomes de produto na tela (17/11, onigiri v5)**: quando ele fala o nome de um sabor/produto, colocar o nome CERTO na tela (ele
  erra nomes ao falar): Classic `"C84"` no meio-baixo (y 1250) + nota mini `"S42"` embaixo quando precisa corrigir (ex.: "*não é
  spicy"). Sabores do Hipoke: Spicy Tuna, Pork Kimchi, Rock Shrimp. Cortar pessoas de fora do grupo que aparecem por acaso.
- **Onigiri v3 (17/11)**: ele sobe clipes em levas — antes de editar, LISTAR a pasta por createdTime e checar buracos na numeração
  IMG_ (faltavam 6517 e 6521 = justamente tuna e camarão). Arquivo com mesmo nome em minúsculo (IMG_6513.mov) = versão que ele
  já aparou: usar no lugar do original. Em review de vários sabores, cada sabor = anúncio + mordida + reação, na ordem que ele comeu.
- **Onigiri (17/11, restaurante barulhento, 13 clipes com amigas)**: `apertar.py` apagou TUDO (ruído de fundo alto: voz não fica
  30 dB acima do piso). Em ambiente barulhento, cortar à mão pelas palavras (whisper medium com word_timestamps) e não rodar apertar.
  Clipes com rotação -90 (3840x2160 no arquivo) já saem verticais no ffmpeg.
- **Gancho animado Classic (12/11, Gula Gula v3)**: frase de abertura falada em blocos de 2–3 palavras, um substituindo o outro no
  ritmo da fala, CAIXA ALTA, **TikTok Sans Bold ("Classic") 96 px** (`"C96"`; 130 cortava nas bordas do TikTok, maior bloco ≤ ~740 px de largura no lettering), branco com sombra, centralizado na
  altura do peito (y 1180) para não cobrir o rosto. Referência: exemplo "BORA / UM PACOTE / DESCONHECIDO". Fontes testadas e
  disponíveis: Barlow, Barlow Condensed, Noto Sans, TikTok Sans (fonts/).
- **Gula Gula (12/11, review de comida, 8 partes)**: pedido "só a junção dos cortes contando a história", SEM lettering e SEM efeitos.
  Em prova de comida, manter ~1,5 s da mordida + a reação ("hmm", "nossa") de cada sabor — por isso NÃO usar apertar.py (ele apaga
  trechos sem voz); cortes à mão pelas palavras com folga. Tirar fala trocada ("agora a carne desfiada" quando era o carpaccio),
  ranking repetido (fica o final) e despedidas duplicadas.
- **Gancho novo (11/11, Welcome)**: ele quer o gancho **estático**, curto e forte, estilo TikTok: palavras-chave em **Anton branca com
  contorno preto** (`["SALE", 0, "A130"]` no lettering), 2 linhas centralizadas em y≈395, acima da cabeça, sem animação, até o
  1º corte. **Sem emoji** nos textos. Vídeo que ele já manda editado (voz + B-roll): manter os cortes dele (1 trecho só, sem
  apertar.py), só lettering + efeitos; clique em cada peça no provador, swish nas mudanças de ambiente, coro no desconto.
- **Altura do texto (09/11)**: rótulos e gancho em **y = 270** (logo abaixo das abas Seguindo/Para você do TikTok, como a referência
  que ele mandou). y 200 ficava "nas barras". Prévia: `preview-posicao-topo.jpg`. (Opção "embaixo" y≈1400 foi sugerida p/ venda,
  ele preferiu o topo.)
- **Respiro final (09/11, Renner v5)**: "diminuir só um pouquinho" → padrão do apertar.py = pausas ≥ 0,4 s saem; folga 0,12 antes /
  0,20 depois; palavra final + 0,25 s. Cuidado: NÃO interromper montagem com REUSE=1 (trecho fica pela metade) — montar.py agora
  confere a duração antes de reaproveitar. Transcrever o resultado em blocos de 8 s (a transcrição corrida pula trechos).
- **Renner v4 (09/11) — regra de corte**: NADA de fundido/transição ("não quero efeito de transição"): `transicao` padrão = 0.
  O que ele quer é **respiro**: todo corte termina ≥ 0,35 s depois da última palavra (apertar.py garante pelas palavras) e começa
  ≥ 0,12 s antes da primeira. Se dois cortes ficam a < 0,15 s um do outro, juntar num trecho contínuo (sem corte). Frase seguida de
  ação (ex.: vestir a jaqueta) = deixar contínuo, não pular para o meio da ação.
- **Ritmo (09/11, Renner v3)**: "zero silêncio" com folga mínima ficou SECO demais. Equilíbrio aprovado em teste: `apertar.py`
  com padrões novos = só tira pausas ≥ 0,5 s, mantém 0,12 s antes e **0,28 s de respiro depois** de cada frase, + fundido 0,16 s.
  Suspiro/leitura longa continuam saindo (são > 0,5 s).
- **Renner (09/11)**: ele achou os cortes "muito secos" → `montar.py` agora faz **fundido de 0,16 s** (imagem + som) em todo corte
  (`"transicao"` no corte.json; 0 = seco). Pediu **um pouco mais claro**: npl 240 nesse vídeo (280 = calibrado do print; menor =
  mais claro). Foto em tela cheia: recortar 9:16 centrado nele (conferir o tamanho real do arquivo!), ~1,6 s, zoom leve.
- **"Trava" (09/11)**: fragmento de fala < 0,6 s entre dois cortes ("E eu", "O", "mas gente") parece travamento. `apertar.py` agora
  junta esses pedaços com o vizinho ou avisa; depois de montar, listar os trechos (< 0,6 s = problema) e conferir que nenhum corte
  começa no meio de palavra (ex.: "…u não tô" — puxar o início para a palavra inteira).
- **Regra (08/11): ZERO silêncio.** Ele quer fora todo suspiro/respiração e toda cena olhando o iPad/lendo sem falar. Depois de
  montar a lista de cortes, SEMPRE rodar `scripts/ferndoc/apertar.py raw/ferndoc/corte.json` (parte os trechos em todo intervalo sem
  voz ≥ 0,25 s) e conferir pela transcrição que nenhuma palavra sumiu. Recalcular os tempos do lettering pelas palavras depois.
- **Intolerância (08/11, opinião/sério)**: tom sério = quase sem efeito (só clique na cartela da manchete), sem coro/teclado/swish.
  Print de manchete vira cartela off-white em tela cheia (3 s) via `{"clipe": cartela.mp4}`. Como editor, sinalizar falas que acusam
  pessoa real identificável e dúvidas factuais (cargo/nome) e deixar ele decidir (ele cortou a acusação; Ana Elisa Santos = deputada
  federal PT-MG). Título longo no gancho: `"G88"` no lettering (tamanho próprio).
- **COR DEFINITIVA (08/11, aprovada: "Perfeito")**: SDR "sem mexer" = conversão HDR->SDR **calibrada pelo print da galeria do iPhone**: hable com
  **npl=280**, sem nenhum ajuste (`"cor": "neutra"`, `"npl": 280` = padrão do montar.py). npl=100 (antes) deixava a pele ~25 % mais
  clara que no iPhone = "estourado"/"cara de tratamento". Se um vídeo novo parecer diferente, pedir 1 print da galeria e recalibrar
  o npl comparando madeira/cortina/pele (script em raw/ferndoc/goldengoose/calib).
- **COR (08/11)**: o modo `"cor": "original"` (HDR mantido) foi REJEITADO ("parece que o HDR está ativado"). Padrão = **`"cor": "neutra"`**
  (igual à Anitta v2: só hable npl=100, sem ajuste). Modo original, se um dia precisar: mantém o HDR (HLG) do iPhone,
  HEVC 10 bits (hvc1), igual à galeria; texto em cinza 191 (branco de referência HLG). Limitação: clipes SDR em tela cheia ainda não
  são aceitos nesse modo (converter o clipe para HLG antes, se precisar). Prévias de quadro para mim: converter só na hora de olhar.
- **Golden Goose True-Star (08/11)**: escreve-se **True-Star** (com hífen) e Ball Star. Sem tratamento de cor. `aparar.py` NÃO serve
  para cenas de ação sem fala (encurta/zera) nem para falas baixas ("Gostei!", "Bora") — use só em trechos de fala e confira; na
  dúvida, cortes manuais pela palavra + checar energia. Ações longas (calçar/amarrar) viram 1,5–2 s. Planos fechados em pé: sem rótulo
  no topo (bate na cabeça).
- **Top 5 Anitta / Equilibrivm I (06/11)**: ranking com clipes em TELA CHEIA 9:16 depois de cada nome (`{"clipe":..., "enquadre":[[t,cx,zoom,cy]...]}`
  no corte.json, um item por plano). Pedidos dele: clipe só no top 5 (menções sem clipe), **~5 s** por clipe, sempre no **refrão**;
  se a Anitta não aparece no refrão, ainda assim usar o refrão (ele preferiu as dançarinas do refrão de Desgraça ao gancho com close
  dela). Achar refrão: transcrever a música e ver a linha que repete; planos: `shots.py`/diferença de quadros; rosto: marcar à mão
  (Haar falha em clipe escuro). **Tirar suspiros**: rodar `scripts/ferndoc/aparar.py` no corte.json (voz 55–60 dB acima do piso;
  suspiro até ~26) e conferir palavras curtas do início ("Rankeando", "do") que ele pode comer. Nesse vídeo ele pediu **sem tratamento
  de cor** (`"cor": "neutra"`), mantendo efeitos sonoros, animação do texto e zoom.
- **Cor (06/11)**: bug sério corrigido no `montar.py` — o ffprobe devolve `arib-std-b67,` (vírgula extra, Dolby Vision) e a
  detecção de HDR falhava: v1/v2 saíram com HLG cru → "pálido, amarelado, cara de HDR". Também faltava etiquetar os trechos como bt709.
  Sempre conferir no `.tag` do trecho (`raw/ferndoc/segs/sNNN.mov.tag`) que a conversão entrou e comparar 1 quadro com a prévia aprovada.
  Look aprovado: opção "2 menos amarelo". Recomendação dada: desligar Vídeo HDR no iPhone (Ajustes → Câmera → Gravar Vídeo).
- **Mondepars v1 aprovado ("ficou TUDO!")** — só pediu tirar a cara de HDR ("a cor fica estranha"). Conversão HDR→SDR do iPhone
  agora é hable npl=100 + gama 1.12 (em `montar.py`); a antiga (mobius npl=203) saturava e alaranjava a pele.
- **Mondepars (06/11, 3 partes, 5min05 → 1min37)**: celular grava a frontal **espelhada** (texto da sacola invertido) — ele prefere **deixar como está**.
  Abertura testada: cold open de 2,6 s com o item mais curioso já vestido ("essa gravata, espetacular") antes do "bora ver o que eu comprei".
  Ele esqueceu a palavra "acervo" na fala → virou rótulo digitado "pro meu acervo" + som de teclado. Emendas entre partes ("eu tinha ficado
  sem memória, continuando", "como eu estava falando") sempre saem. Rótulos no topo (y≈210) batem na cabeça em planos em pé/close:
  conferir cada um e descer para o peito (y 900–1450) quando precisar. Montagem por trechos (`montar.py`, `REUSE=1` reaproveita).
- 1ª tentativa (sushi, 04/11): caixa branca + whoosh em todo corte = "péssimo". Nunca repetir.
