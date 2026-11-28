# Asset Factory — handoff local de desenvolvimento (REV1)

## Escopo

A Foundation pode baixar e validar os seis GLBs PBR originais reconstruídos em staging. O pacote é fixado à [PR #17 do Asset Factory](https://github.com/Jugadru/apex-asset-factory/pull/17), revisão `e99d92c9f561fb85a4a1cfbd17fcb31deb50521b`. Seu uso é experimental e opt-in.

[Download do ZIP de staging](https://github.com/Jugadru/apex-asset-factory/releases/download/staging-foundation-rev1/APEX_FOUNDATION_ASSETS_STAGING_REV1.zip). O proprietário autorizou a redistribuição pública dos seis GLBs e das texturas deste pacote. O ZIP tem 4.839.601 bytes e SHA-256 `7361c1b21e3825366d97c5221df253284c84fe2f80d20d0be327f9847f6397da`. O manifesto tem SHA-256 `880d76f8582a90e098e7ecd31701a1bc9ed1d5c5739615504753d11a11b05ab3`.

| ID (assets/<ID>/asset.glb) | Triângulos | LODs nativos | SHA-256 |
|---|---:|---:|---|
| 2012_LOD0 | 11804 | 109 | 70362876f47ddbdd6600c7e1af9f884201f973a3f8c01ef106dbafabfb87fa1a |
| 2012_LOD1 | 6844 | 65 | 96c7c5a13851fb371e1eae2caa7ae8cc8bf1ec3094e10e44227b252e8cca38e4 |
| 2012_LOD2 | 4252 | 45 | 76888d31c4620cc02ed3b2cca6c77f15c2893108ae945a54963ead9c623fb809 |
| gt_LOD0 | 15080 | 125 | 1db41fd9b2657e5fa190259ab7b693a5b1a23557f8e7dd8cc53178b4643133b7 |
| gt_LOD2 | 4904 | 53 | 160b628e107e25cb579e676837955e70936323ee04e0fdeec7a92490018e40d6 |
| endurance_LOD0 | 15116 | 123 | 86074d15582511c048d459c2761d19587eb3bb32bfba63dcd5ffc36491689adc |

Proveniência: geometria original procedimental regenerada de blobs verificados; PBR/UV0 por adaptador experimental local. Não corresponde byte a byte ao artefato histórico v0.3.0.2. Texturas 256px (inclusive GT LOD2, diferente da variante histórica 512px). Nenhuma textura externa. Licença declarada ORIGINAL pela fonte; a autorização de redistribuição cobre este pacote experimental. A assinatura de promoção segue pendente.

## Validação observada em 28/11/2026

- Blender 5.3 RC f78a5e153839: 6/6 GLBs passaram nos gates originais PBR, UV0 e tangentes; 174.000 cantos.
- Godot 4.7.2 ed1daf0bf: 6/6 no mesmo projeto novo e novamente após extrair o ZIP em diretório limpo; 58.000 triângulos base, 520 níveis automáticos, zero tangentes inválidas.
- Verificador offline: integridade PASS; quatro casos negativos rejeitados (path traversal, modificação de byte, arquivo ausente, tentativa de alterar status de promoção).
- O pacote base NÃO contém UV2. É um fluxo paralelo de staging, não uma redução dos gates do atlas. O protótipo nativo REV2 preservou todos os LODs e 42 pares A/B, mas não está homologado.
- Nova tentativa UV0: 906 faces degeneradas corrigidas com deslocamento máximo 1.1920928955078125e-7, 42/42 comparações pixel a pixel idênticas; FAIL no recálculo de tangentes do Blender para exportação de todos os níveis. Não incluída nos GLBs de staging.
- CI nativo remoto, GPU física, baking de produção, integração no consumidor e revisão artística: não aprovados nesta entrega. O tar.xz Blender atualmente anexado não coincide com SHA fixado, embora executável recuperado anterior funcione. Não substituir o hash esperado.

## Consumo opt-in

A partir do checkout da Foundation, com Python 3.10+ e Godot 4.7.2 no PATH:

```sh
project="$(mktemp -d)/vehicle-staging-rev1"
python3 tools/apex_vehicle_staging.py "$project"
cp tools/vehicle_staging_grid.gd "$project/"
godot --headless --path "$project" --editor --import
godot --headless --path "$project" --script verify_assets.gd
godot --headless --path "$project" --script vehicle_staging_grid.gd
```

O instalador verifica o ZIP, o manifesto e cada GLB antes de gravar o projeto da versão selecionada. Use `--bundle /caminho/para/o.zip` para reinstalar a partir de uma cópia local com o mesmo hash. O job `vehicle-staging` executa o download e a importação nativa a partir do SHA candidato.

Para medir e capturar a grade com o renderizador Compatibility, execute `godot --path "$project" --resolution 1280x720 --disable-vsync --script vehicle_staging_grid.gd -- 4 /caminho/grade.png`. O argumento aceita de uma a quatro cópias da matriz de seis veículos e registra 120 frames após 20 frames de aquecimento.

Para atualizar, instale cada revisão candidata em um diretório novo e só a selecione após a validação. Para reverter, volte ao diretório da revisão anteriormente validada ou descarte o diretório experimental e reinstale o ZIP fixado. O ambiente e o registry de produção ficam fora desse fluxo.
