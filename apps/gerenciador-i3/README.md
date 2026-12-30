# Gerenciador do i3

Interface gráfica (GTK 3) para instalar, configurar e manter o [i3wm](https://i3wm.org/) sem editar arquivos à mão.

![Resumo de atalhos](imagens/resumo-atalhos.png)

## O que faz

- Instala o i3, a barra, menus e programas de apoio (apt ou xbps).
- Edita aparência, atalhos, programas ao iniciar e regras de janela.
- Configura a polybar, o rofi, o menu de energia e a inatividade.
- Abre um calendário ao clicar na data da barra.
- Valida o config com `i3 -C` e faz backup antes de gravar.
- Salva perfis, faz backup e restauração, cuida de impressoras e manutenção.

## Onde funciona

| Sistema | Situação |
| --- | --- |
| Ubuntu 24.04 | Interface, i3, polybar e calendário testados em tela virtual |
| Debian, Linux Mint, elementary e outros com apt | Previsto no código, ainda não testado nesta versão |
| Void Linux (glibc) | Previsto no código, ainda não testado nesta versão |

Os espaçamentos (*gaps*) exigem i3 4.22 ou mais novo. A instalação completa como root, com senha, e o uso com vários monitores ainda não foram testados.

## Instalação

### 1. Instale o necessário para abrir o gerenciador

Debian, Ubuntu e derivados:

```bash
sudo apt update
sudo apt install git python3 python3-gi gir1.2-gtk-3.0
```

Void Linux:

```bash
sudo xbps-install -S git python3 python3-gobject gtk+3
```

### 2. Baixe e execute

```bash
git clone https://github.com/lucskydev/Linux.git
cd Linux/apps/gerenciador-i3
./src/i3-manager
```

Rode com o seu usuário, **sem** `sudo`. A senha é pedida só quando necessária.

### 3. Instale e configure o i3 pela interface

1. Abra **Instalação do i3** → **1. Pacotes**.
2. Confira os itens marcados e clique em **Ver comandos** se quiser saber o que será executado.
3. Clique em **Instalar selecionados**.
4. Em **2. Configuração inicial**, clique em **Configurar agora**.
5. Encerre a sessão e escolha **i3** na tela de login.

## Sistema sem interface gráfica

Depois do passo 1 e do `git clone`, veja o plano sem alterar nada (troque `maria` pelo seu usuário):

```bash
python3 src/i3-manager --instalar-base --usuario maria --simular
```

Se estiver tudo certo, rode sem `--simular`. Use `--sem-tela-de-login` para entrar com `startx`.

Ao executar pelo código-fonte, o comando `gerenciador-do-i3` e o atalho Super+Shift+M não são criados. Abra o gerenciador pelo caminho `src/i3-manager`.

## Uso diário

| Atalho padrão | Ação |
| --- | --- |
| Super+Enter | Terminal |
| Super+D | Lançador de programas |
| Super+Tab | Alternar entre janelas |
| Super+Shift+Q | Fechar janela |
| Super+Shift+E | Menu de energia |
| Super+Shift+C | Recarregar o i3 |

Na interface, **Validar** só confere a configuração. **Aplicar** (Ctrl+S) grava e recarrega o i3.

## Calendário na barra

![Calendário](imagens/calendario.png)

Clique na data para abrir e clique de novo para fechar. Usa `gsimplecal` e `xdotool`, que estão na lista de instalação. Para desligar: **Barra (polybar)** → **Itens** → **Relógio e data**.

![Configuração da barra](imagens/barra-polybar.png)

## Atualizar

```bash
cd Linux
git pull
```

Depois abra o gerenciador, instale os itens novos e clique em **Aplicar**. Para a barra mudar, a opção **Gerenciar a polybar por este app** precisa estar ligada.

## Onde ficam os arquivos

| Caminho | Conteúdo |
| --- | --- |
| `~/.config/i3/` | Config do i3 e scripts |
| `~/.config/polybar/` | Barra |
| `~/.config/i3-manager/profiles/` | Perfis salvos |
| `~/.config/i3-manager/backups/` | Backups automáticos |

## Problemas comuns

| Sintoma | O que fazer |
| --- | --- |
| `No module named 'gi'` | Instale os pacotes do passo 1 |
| A barra não mudou | Ligue **Gerenciar a polybar por este app** e clique em **Aplicar** |
| O calendário não abre | Instale **Calendário da barra** na aba de instalação |
| A janela aparece cortada | Limitação conhecida em telas estreitas (menos de 1300 px) |
| Quero voltar a um config anterior | **Perfis e backups** → selecione o backup → **Restaurar** → **Aplicar** |

## Testes

```bash
python3 tests/test_i3_manager.py
```

Veja também o [manual de opções](MANUAL.md).
