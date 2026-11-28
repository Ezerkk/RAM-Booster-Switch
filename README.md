# RAM Booster — Nintendo Switch (Ultrahand Package)

**Criador:** [Ezerkk](https://github.com/Ezerkk)  
**Versão:** `2.0.0`  
**Compatibilidade:** Atmosphère **1.9.x – 1.12.2** (Horizon OS **20.0.0 – 23.5.0**) + **Ultrahand Overlay v2.2.1+** + **Hekate (`pkg3` / `fss0`)**

Um pacote `.package` para o **Ultrahand Overlay** focado em liberar mais memória RAM do sistema (`System Pool`) no Nintendo Switch desbloqueado para rodar **sysmodules** (SaltyNX, sys-clk, MissionControl, Ultrahand, emuiibo, sys-patch, etc.) e **mods pesados de LayeredFS** (como *Tears of the Kingdom / TKMM*, *Super Smash Bros. Ultimate*, *Pokémon*, etc.) sem crashes por falta de memória (`Data abort 0x101` / `Out of Memory`).

---

## Novidades da v2.0.0

- **Suporte total ao Atmosphère 1.12.x (`1.12.0` / `1.12.1` / `1.12.2` — HOS até `23.5.0`)**, com kernels `mesosphere` gerados diretamente a partir do `package3` oficial do Atmosphère `1.12.2` (compatível com espaço de endereçamento de 42 bits, ShadowStack e CTR-DRBG).
- **Novos perfis acima de 40 MB:** agora com opções de **50 MB (`51.85 MB`)**, **60 MB (`61.85 MB`)** e **64 MB Extremo (`65.85 MB`)**, todos combinados com o patch de **+1.85 MB** no `NonSecureSystemPool`!
- **Modo Seguro (`41.85 MB` na HOS 23.x):** mantém o navegador web / eShop 100% funcionais enquanto soma **+1.85 MB** aos 40 MB nativos do Atmosphère 1.12.1+.
- **Retrocompatibilidade completa:** inclui os 5 perfis (`Seguro`, `40 MB`, `50 MB`, `60 MB`, `64 MB`) também para Atmosphère **1.9**, **1.10** e **1.11**.
- **Suporte a múltiplos arquivos INI do Hekate:** escolha entre `/bootloader/hekate_ipl.ini` (padrão) ou qualquer `/bootloader/ini/*.ini` na aba **Avançado**.
- **Proteção contra versão incompatível:** verifica se existe o binário correspondente à versão instalada do Atmosphère antes de modificar o `hekate_ipl.ini`, evitando tela preta após futuras atualizações do CFW.
- **Script automatizado incluso (`tools/patch_mesosphere.py`)** para gerar novos binários facilmente quando futuras versões do Atmosphère forem lançadas.

---

## Perfis Disponíveis

| Perfil | RAM Extra (Applet Pool) | Bônus Sistema | Total Liberado | Navegador / eShop | Recomendação |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Seguro** | Padrão AMS (`40 MB` na HOS 23.x) | `+1.85 MB` | **41.85 MB** *(HOS 23.x)* | **100% Funcional** | Uso diário sem compromissos |
| **40 MB** | `40 MB` (forçado HOS 20–23.5) | `+1.85 MB` | **41.85 MB** | OK na HOS 23.x / Afetado na 20–22 | Usuários em HOS 20.x–22.x |
| **50 MB** | `50 MB` | `+1.85 MB` | **51.85 MB** | Pode falhar em páginas pesadas | **Recomendado** para mods pesados + sysmodules |
| **60 MB** | `60 MB` | `+1.85 MB` | **61.85 MB** | Provavelmente indisponível | Modpacks muito pesados (TOTK, Smash, etc.) |
| **64 MB Extremo** | `64 MB` | `+1.85 MB` | **65.85 MB** | Indisponível | Máximo experimental (exige segurar `A`) |

> **Nota sobre jogos e homebrews:** Nenhum perfil remove RAM da **Application Pool** (os `3285 MB` dedicados aos jogos permanecem intactos!). A memória extra é realocada da **Applet Pool** (`507 MB` padrão) e da margem excedente do `NonSecureSystemPool` (`+1.85 MB`), sendo disponibilizada dinamicamente pelo `ProcessManager` (`pm`) do Atmosphère para sysmodules, overlays e `ams.mitm` (LayeredFS).

---

## Requisitos

1. Nintendo Switch desbloqueado com **Atmosphère `1.9.x` – `1.12.2`** (compatível com **Atmosphère Vanilla, CNX Pack `23.5.0-2`, HATS e Kefir**).
   > ℹ️ **Nota para usuários do CNX Pack:** Os binários `1.12` deste projeto usam como base o kernel **Mesosphère oficial do Atmosphère `1.12.2`** (100% fiel à ABI oficial da HOS 23.x). Funciona normalmente na entrada padrão `[ATMOSPHERE]` (`/bootloader/hekate_ipl.ini`) e também em `/bootloader/ini/sys_cfw.ini` ou `homebrew_sys.ini` (selecionável na aba **Avançado → `*Bootloader INI`**). A entrada `[ORIGINAL]` (`stock=1`) ignora automaticamente a chave `kernel=`.
2. **Hekate** inicializando o Atmosphère via **`pkg3`** (ou `fss0`) no `hekate_ipl.ini` (ou `/bootloader/ini/*.ini`).
   > ⚠️ **Importante:** Se você inicia diretamente pelo `payload=bootloader/payloads/fusee.bin`, o Hekate **não** lê a chave `kernel=` do `hekate_ipl.ini`. Use uma entrada `pkg3=atmosphere/package3` no Hekate para que o kernel customizado seja carregado.
3. **Ultrahand Overlay** (`v2.2.1+` recomendado, testado até `v2.5.4`).

---

## Instalação

1. Baixe o arquivo `RAM_Booster_Ezerkk_v2.0.0.zip` na aba **Releases**.
2. Extraia a pasta `RAM Booster` para o cartão SD em:
   ```text
   sdmc:/switch/.packages/RAM Booster/
   ```
3. Abra o **Ultrahand Overlay** (`L + D-Down + R3` ou seu atalho configurado) → **Packages** → **RAM Booster**.
4. Escolha o perfil desejado (ex.: **Boost 50 MB - 51.85 MB**) e aguarde o reinício automático.

### Como desativar (ou recuperar após atualizar o Atmosphère)

- Pelo overlay: abra **RAM Booster** → **Desativar Boost (Padrao)**.
- Manualmente (pelo PC/Hekate UMS): abra `sdmc:/bootloader/hekate_ipl.ini` e remova a linha `kernel=atmosphere/mesosphere_*.bin`.

> ⚠️ **Antes de atualizar para uma futura versão principal do Atmosphère (ex.: 1.13.x):** desative o boost primeiro para evitar incompatibilidade de kernel no boot!

---

## Como funciona tecnicamente

O Atmosphère carrega o kernel **Mesosphère**, onde duas funções em `libraries/libmesosphere/source/board/nintendo/nx/kern_k_system_control.cpp` controlam o tamanho dos pools de memória:

1. `KSystemControl::Init::GetAppletPoolSize()` — subtrai `ExtraSystemMemoryForAtmosphere` dos `507 MB` da Applet Pool (no AMS `1.12.2`: `40 MB` na HOS 23.x, `7 MB` na HOS 21–22.x e `14 MB` na HOS 20.x). Nos perfis `40/50/60/64 MB`, esse valor é ajustado para `40 / 50 / 60 / 64 MB` em todas as versões do HOS.
2. `KSystemControl::Init::GetMinimumNonSecureSystemPoolSize()` — reduz `MinimumSizeWithFatal` em ~`1.85 MB` (técnica de Craftyawesome), liberando mais RAM para o `System Pool` sem tocar na Applet Pool.

O `ProcessManager` (`stratosphere/pm/source/impl/pm_spec.cpp`) calcula o limite do `ResourceLimitGroup_System` **dinamicamente** no boot (`total_memory - application_size - applet_size - 5_MB`), portanto **100% da memória liberada** fica disponível automaticamente para sysmodules, overlays e `ams.mitm`.

### Gerando binários para futuras versões do Atmosphère

```bash
python tools/patch_mesosphere.py /caminho/para/atmosphere/package3 1.13 "RAM Booster/data"
```

---

## Créditos e Licença

- **Autor / Manutenção:** **Ezerkk**
- **Agradecimentos:**
  - [Atmosphère-NX](https://github.com/Atmosphere-NX/Atmosphere) (`SciresM`, `hexkyz`, `alula`, `TuxSH`, `fincs` e colaboradores) pelo kernel **Mesosphère** e CFW Atmosphère.
  - [ppkantorski](https://github.com/ppkantorski/Ultrahand-Overlay) pelo **Ultrahand Overlay** e **Memory-Kit**.
  - [Craftyawesome](https://github.com/Craftyawesome/Atmosphere) pelo patch de +1.85 MB no `MinimumSizeWithFatal`.

Distribuído sob a licença **GPL-2.0** (compatível com os binários derivados do Atmosphère/Mesosphère). Consulte o arquivo [LICENSE](LICENSE).
