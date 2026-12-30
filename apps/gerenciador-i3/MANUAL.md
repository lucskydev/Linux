# Opções de linha de comando

Execute a partir de `apps/gerenciador-i3`.

| Comando | O que faz |
| --- | --- |
| `./src/i3-manager` | Abre a janela |
| `./src/i3-manager --ajuda` | Lista as opções principais |
| `./src/i3-manager --selftest` | Mostra as versões do Python, GTK, i3 e polybar |
| `./src/i3-manager --configurar` | Gera as configurações do usuário atual, sem janelas. Não use como root |
| `./src/i3-manager --instalar-base` | Instala Xorg, tela de login, i3, barra e programas |

Complementos de `--instalar-base`:

| Opção | O que faz |
| --- | --- |
| `--simular` | Mostra o plano sem alterar nada |
| `--sim` | Não pede confirmação |
| `--usuario NOME` | Define quem vai usar o i3 |
| `--sem-tela-de-login` | Não instala o LightDM; entre com `startx` |

Na simulação os repositórios não são atualizados. Em sistema recém-instalado, rode antes `apt-get update` ou `xbps-install -S`.
