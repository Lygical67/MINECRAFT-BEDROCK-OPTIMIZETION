# MCBooster

Otimizador para **Minecraft Bedrock** (Windows, Android/Termux): limpa cache do jogo e do sistema, move fotos repetidas para quarentena e aplica um perfil leve nas opcoes graficas.

## Uso
```
python -m mcbooster tudo            # SIMULACAO: mostra o que seria feito
python -m mcbooster tudo --aplicar  # executa de verdade
python -m mcbooster cache --aplicar
python -m mcbooster fotos --fotos "C:\Users\voce\Pictures" --aplicar
python -m mcbooster opcoes --aplicar
```
Requer Python 3.10+. Sem dependencias externas.

## Seguranca
- Padrao e **simulacao**; so age com `--aplicar`.
- Nunca mexe em `minecraftWorlds`, resource/behavior/skin packs.
- Fotos repetidas (identicas byte a byte) vao para `_duplicadas_mcbooster`, nada e apagado.
- `options.txt` ganha backup `.bak` e so muda chaves que ja existem.
- Feche o Minecraft antes de rodar.

## Testes
`pip install pytest && python -m pytest -q`
