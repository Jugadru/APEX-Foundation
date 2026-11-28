# Asset Factory — handoff local de desenvolvimento (REV1)

## Escopo

A Foundation pode validar os seis GLBs PBR originais reconstruídos em staging sem depender de uma release publicada. Não é promoção, pin oficial de runtime, nem aprovação assinada. A PR do Asset Factory [#17](https://github.com/Jugadru/apex-asset-factory/pull/17) permanece draft, HEAD `e99d92c9f561fb85a4a1cfbd17fcb31deb50521b`. O atlas UV2 continua bloqueado; não se altera o registry nem a versão Foundation.

Pacote local entregue ao proprietário: `APEX_FOUNDATION_ASSETS_STAGING_REV1.zip` (4.839.601 bytes). SHA-256 `7361c1b21e3825366d97c5221df253284c84fe2f80d20d0be327f9847f6397da`. Manifesto SHA-256 `880d76f8582a90e098e7ecd31701a1bc9ed1d5c5739615504753d11a11b05ab3`. Os bytes não estão hospedados neste repositório; o proprietário deve fornecer o ZIP local. O pacote contém GLBs, perfis de importação, projeto Godot isolado, verificadores e evidências. Não baixar automaticamente, não extrair em checkout de jogo, não substituir assets aprovados.

| ID (assets/<ID>/asset.glb) | Triângulos | LODs nativos | SHA-256 |
|---|---:|---:|---|
| 2012_LOD0 | 11804 | 109 | 70362876f47ddbdd6600c7e1af9f884201f973a3f8c01ef106dbafabfb87fa1a |
| 2012_LOD1 | 6844 | 65 | 96c7c5a13851fb371e1eae2caa7ae8cc8bf1ec3094e10e44227b252e8cca38e4 |
| 2012_LOD2 | 4252 | 45 | 76888d31c4620cc02ed3b2cca6c77f15c2893108ae945a54963ead9c623fb809 |
| gt_LOD0 | 15080 | 125 | 1db41fd9b2657e5fa190259ab7b693a5b1a23557f8e7dd8cc53178b4643133b7 |
| gt_LOD2 | 4904 | 53 | 160b628e107e25cb579e676837955e70936323ee04e0fdeec7a92490018e40d6 |
| endurance_LOD0 | 15116 | 123 | 86074d15582511c048d459c2761d19587eb3bb32bfba63dcd5ffc36491689adc |

Proveniência: geometria original procedimental regenerada de blobs verificados; PBR/UV0 por adaptador experimental local. Não corresponde byte a byte ao artefato histórico v0.3.0.2. Texturas 256px (inclusive GT LOD2, diferente da variante histórica 512px). Nenhuma textura externa. Licença declarada ORIGINAL pela fonte; revisão de direitos e assinatura de promoção ainda pendentes.

## Validação observada em 28/11/2026

- Blender 5.3 RC f78a5e153839: 6/6 GLBs passaram nos gates originais PBR, UV0 e tangentes; 174.000 cantos.
- Godot 4.7.2 ed1daf0bf: 6/6 no mesmo projeto novo e novamente após extrair o ZIP em diretório limpo; 58.000 triângulos base, 520 níveis automáticos, zero tangentes inválidas.
- Verificador offline: integridade PASS; quatro casos negativos rejeitados (path traversal, modificação de byte, arquivo ausente, tentativa de alterar status de promoção).
- O pacote base NÃO contém UV2. É um fluxo paralelo de staging, não uma redução dos gates do atlas. O protótipo nativo REV2 preservou todos os LODs e 42 pares A/B, mas não está homologado.
- Nova tentativa UV0: 906 faces degeneradas corrigidas com deslocamento máximo 1.1920928955078125e-7, 42/42 comparações pixel a pixel idênticas; FAIL no recálculo de tangentes do Blender para exportação de todos os níveis. Não incluída nos GLBs de staging.
- CI nativo remoto, GPU física, baking de produção, integração no consumidor e revisão artística: não aprovados nesta entrega. O tar.xz Blender atualmente anexado não coincide com SHA fixado, embora executável recuperado anterior funcione. Não substituir o hash esperado.

## Consumo opt-in

Verificar SHA do ZIP antes de extrair manualmente em workspace novo, isolado. Verificar manifesto contra o hash acima e executar no workspace:
```sh
python3 verify_bundle.py .
/caminho/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --editor --import
/caminho/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --script verify_assets.gd
```
Registrar os receipts de cada consumidor. Não repinar registry, não importar automaticamente no jogo, não contornar revisão ou assinatura. Rollback: descartar workspace de staging. Esta proposta só documenta o handoff local; não publica binários, não altera código esportivo, não autoriza merge ou release.
