# 360rs

Plataforma para publicar fotos 360 (Insta360 X6) e tours virtuais que podem ser incorporados em sites de terceiros, como a página de um imóvel numa imobiliária.

## Estado atual (passo 2 de 4)

- `viewer.html?tour=<id>`: visualizador 360 com navegação entre cômodos (pontos clicáveis na imagem). Usa [Photo Sphere Viewer](https://photo-sphere-viewer.js.org/) 5.15.1, carregado de CDN, sem etapa de build.
- `tours/<id>/tour.json`: define os cômodos de um tour e as ligações entre eles.
- `scripts/preparar_foto.py`: reduz a foto exportada da câmera para a web e gera uma miniatura.

- `gerar-embed.html`: gera o código que a imobiliária cola na página do imóvel. Dentro do site dela aparece uma capa com miniatura; o tour (e as fotos pesadas) só carrega quando o visitante clica.
- `exemplo-imobiliaria.html`: página fictícia de imóvel para testar como o tour aparece.

Na `viewer.html`, a capa aparece automaticamente quando a página está dentro de um iframe. `?capa=1` força a capa e `?capa=0` abre o tour direto. O campo opcional `"capa"` no `tour.json` escolhe outra imagem de capa (o padrão é a miniatura do primeiro cômodo).

- `editor.html?tour=<id>`: editor privado do tour. Clicando na foto, cria, move e apaga setas; renomeia cômodos; define o ponto inicial; inclui no tour as fotos listadas em `"extras"` no `tour.json`. Dentro do Claude, as mudanças ficam no banco de dados do artifact; fora dele, ficam só no navegador (provisório até o passo 4).

Próximos passos: envio de fotos novas pelo painel e hospedagem gratuita (passo 4).

## Preparar as fotos

As fotos da X6 exportadas pelo Insta360 Studio têm 15520×7760 px e ~49 MB. Isso é pesado demais para uma página e maior que o limite de textura de muitos celulares. O script gera uma versão de 8192×4096 px (~3 MB) sem metadados (remove GPS e dados da câmera) e uma miniatura 800×450:

```bash
pip install Pillow
python3 scripts/preparar_foto.py FOTO.jpg tours/meu-tour/media/sala
```

As pastas `tours/*/media/` ficam fora do Git (`.gitignore`), porque o repositório é público e os arquivos são pesados. No passo 4 eles irão para um armazenamento em nuvem.

## Montar um tour

Crie `tours/<id>/tour.json`:

```json
{
  "title": "Apartamento 101",
  "start": "sala",
  "nodes": [
    {
      "id": "sala",
      "name": "Sala",
      "panorama": "media/sala/pano.jpg",
      "thumbnail": "media/sala/thumb.jpg",
      "links": [{ "nodeId": "cozinha", "position": { "yaw": "90deg", "pitch": "-10deg" } }]
    }
  ]
}
```

`yaw` é o ângulo horizontal do ponto clicável (0° é o centro da foto, -180° a borda esquerda, 180° a direita) e `pitch` o vertical (negativo aponta para baixo).

## Rodar localmente

```bash
python3 -m http.server 8000
# abra http://localhost:8000/viewer.html?tour=demo
```
