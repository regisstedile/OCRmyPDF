# 🔧 Instalar Git no Windows

## 📥 Download

1. Acesse: **https://git-scm.com/download/win**
2. Baixe o instalador (Git for Windows)
3. Execute o instalador

## ⚙️ Instalação (Configurações Recomendadas)

Durante a instalação, use estas configurações:

### Editor
- **Padrão**: Vim (ou escolha outro se preferir)

### Ajustando o nome do branch inicial
- **Padrão**: Let Git decide
- **Recomendado**: Override the default branch name → `main`

### PATH Environment
- **Recomendado**: Git from the command line and also from 3rd-party software
  (Permite usar `git` de qualquer lugar)

### HTTPS Transport Backend
- **Padrão**: Use the OpenSSL library

### Line Ending Conversions
- **Padrão**: Checkout Windows-style, commit Unix-style line endings

### Terminal Emulator
- **Padrão**: Use Windows' default console window

### Default Behavior
- **Padrão**: Default (fast-forward or merge)
- **Recomendado**: Git Credential Manager (para autenticação GitHub)

### Extra Options
- ✅ Enable file system caching
- ✅ Enable symbolic links

## ✅ Verificar Instalação

Após instalar, **feche e reabra o terminal** e execute:

```powershell
git --version
```

Deve mostrar algo como: `git version 2.43.0.windows.1`

## 🔐 Configurar Git (Primeira Vez)

```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

## 🚀 Após Instalar

Depois de instalar o Git, execute estes comandos no diretório do projeto:

```bash
git init
git add .
git commit -m "Projeto OCRmyPDF - Sistema automático de OCR para PDFs"
git branch -M main
git remote add origin https://github.com/regisstedile/ocr.git
git push -u origin main
```

## ⚠️ Autenticação GitHub

Se pedir usuário/senha ao fazer `git push`:

1. **NÃO use sua senha do GitHub**
2. Use um **Personal Access Token**:
   - Acesse: https://github.com/settings/tokens
   - Clique em "Generate new token (classic)"
   - Marque permissões: `repo` (acesso completo aos repositórios)
   - Copie o token gerado
   - Use o token como senha quando pedir

## 📝 Resumo

1. Baixar Git: https://git-scm.com/download/win
2. Instalar com opções padrão (marcar "Add to PATH")
3. Fechar e reabrir terminal
4. `git --version` (verificar)
5. `git config --global user.name "Nome"`
6. `git config --global user.email "email"`
7. Executar comandos do projeto

