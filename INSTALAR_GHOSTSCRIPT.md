# Como Instalar Ghostscript no Windows

O OCRmyPDF pode precisar do Ghostscript para processar alguns tipos de PDF.

## Instalação Rápida

### Opção 1: Instalador Oficial (Recomendado)

1. **Baixe o Ghostscript:**
   - Acesse: https://www.ghostscript.com/download/gsdnld.html
   - Baixe a versão mais recente para Windows (ex: `gs1000w64.exe`)

2. **Instale:**
   - Execute o instalador
   - **IMPORTANTE**: Durante a instalação, marque a opção "Add to PATH"
   - Ou anote o caminho de instalação (geralmente: `C:\Program Files\gs\gs10.xx.x\bin`)

3. **Adicionar ao PATH (se necessário):**
   - Pressione `Win + R`, digite `sysdm.cpl` e pressione Enter
   - Vá em "Avançado" → "Variáveis de Ambiente"
   - Em "Variáveis do sistema", encontre "Path" e clique em "Editar"
   - Clique em "Novo" e adicione o caminho do bin (ex: `C:\Program Files\gs\gs10.xx.x\bin`)
   - Clique em "OK" em todas as janelas

4. **Verificar instalação:**
   ```powershell
   gswin64c --version
   ```

### Opção 2: Via Chocolatey (se tiver instalado)

```powershell
choco install ghostscript
```

### Opção 3: Via Scoop (se tiver instalado)

```powershell
scoop install ghostscript
```

## Após Instalar

1. **Reinicie o terminal/PowerShell** para que o PATH seja atualizado

2. **Teste a instalação:**
   ```powershell
   gswin64c --version
   ```

3. **Execute o processamento novamente:**
   ```powershell
   python processar_arquivo.py
   ```

## Nota

Alguns PDFs podem ser processados sem Ghostscript, mas outros (especialmente PDFs com imagens complexas) podem requerê-lo. Se você encontrar erros relacionados ao Ghostscript, instale-o seguindo os passos acima.

