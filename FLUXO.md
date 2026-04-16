A Mecânica da Forja (Pipeline de Compilação)

O builder do HyperOS não tem interface gráfica; ele é uma CLI de força bruta construída em Python. O fluxo de execução obedece à seguinte sequência cronológica:

1. Dissecção (unpack_mtz.py)

O script localiza o arquivo base Jiyan_Minimal_Base.mtz, extrai sua estrutura como um arquivo ZIP comum e navega até as pastas críticas: com.android.systemui, com.miui.home e lockscreen.

2. Injeção Alquímica (dracula_injector.py)

Ícones: Lê a pasta incoming_assets/ (vinda do Beholder) e substitui os PNGs do sistema base pelos ícones arredondados.

Cores (XML): Varre os arquivos theme_values.xml. Tudo o que for cor de acento ou background no Android é reescrito com a matemática hexadecimal do Dracula Theme (#282a36, #bd93f9, #ff79c6, etc.).

Transparência: Modifica as tags de painel de volume e controle para 0xCC282A36 (Adicionando o Alpha Channel CC para 80% de opacidade forçada).

3. O Despertar Dinâmico (boot_and_lock.py)

Processa um arquivo .gif na raiz, fatia em /part0, gera o desc.txt com FPS correto, e zipa sem compressão como bootanimation.zip.

Atualiza o manifest.xml da lockscreen para sobrepor a porcentagem de bateria dinamicamente.

4. Reempacotamento (pack_and_sign.py)

Zipa todo o diretório processado de volta para a extensão .mtz, pronto para ser aplicado via MIUI Theme Editor ou via módulos Magisk/KernelSU.
