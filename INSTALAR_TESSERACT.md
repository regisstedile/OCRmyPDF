# Como Instalar Tesseract OCR no Windows

O OCRmyPDF requer o Tesseract OCR instalado no sistema. Siga os passos abaixo:

## Opção 1: Instalador Oficial (Recomendado)

1. **Baixe o instalador:**
   - Acesse: https://github.com/UB-Mannheim/tesseract/wiki
   - Baixe a versão mais recente para Windows (ex: `tesseract-ocr-w64-setup-5.x.x.exe`)

2. **Instale o Tesseract:**
   - Execute o instalador
   - **IMPORTANTE**: Durante a instalação, marque a opção "Add to PATH"
   - Ou anote o caminho de instalação (geralmente: `C:\Program Files\Tesseract-OCR`)

3. **Adicionar ao PATH (se não marcou durante instalação):**
   - Pressione `Win + R`, digite `sysdm.cpl` e pressione Enter
   - Vá em "Avançado" → "Variáveis de Ambiente"
   - Em "Variáveis do sistema", encontre "Path" e clique em "Editar"
   - Clique em "Novo" e adicione: `C:\Program Files\Tesseract-OCR`
   - Clique em "OK" em todas as janelas

4. **Instalar pacotes de idioma:**
   - Durante a instalação, selecione os idiomas que precisa:
     - Portuguese (por)
     - English (eng)
   - Ou baixe depois de: https://github.com/tesseract-ocr/tessdata

5. **Verificar instalação:**
   ```powershell
   tesseract --version
   ```

## Opção 2: Via Chocolatey (se tiver instalado)

```powershell
choco install tesseract
```

## Opção 3: Via Scoop (se tiver instalado)

```powershell
scoop install tesseract
```

## Após Instalar

1. **Reinicie o terminal/PowerShell** para que o PATH seja atualizado

2. **Teste a instalação:**
   ```powershell
   tesseract --version
   ```

3. **Execute o processamento novamente:**
   ```powershell
   python processar_arquivo.py
   ```

## Verificar se está funcionando

Execute no PowerShell:
```powershell
tesseract --list-langs
```

Deve mostrar os idiomas instalados, incluindo `por` (português) e `eng` (inglês).

## Problemas Comuns

### "tesseract não é reconhecido"
- O Tesseract não está no PATH
- Reinicie o terminal após adicionar ao PATH
- Verifique se o caminho está correto

### "Não encontrou idioma português"
- Instale o pacote de idioma português durante a instalação
- Ou baixe manualmente de: https://github.com/tesseract-ocr/tessdata
- Coloque o arquivo `.traineddata` em: `C:\Program Files\Tesseract-OCR\tessdata`

