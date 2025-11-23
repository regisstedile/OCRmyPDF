# 🔐 Configurar SSH no GitHub

## ✅ Sua Chave SSH Pública

Sua chave SSH pública já foi gerada. Agora você precisa adicioná-la ao GitHub.

## 📋 Passo a Passo

### 1. Copiar Chave SSH Pública

Sua chave SSH pública é:
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDdfEWB2o6KTMGOmyPvhDmuW6ZpefOQdZwKuXYNHNXBEziGjyqxNDkzq7RG+urI69EW4eb0Aap7L1h3h5mndkRa00hfC5gpUBfBsAWKcJkshIhkivZ9AcJi31R9zEy6gGoM2je/d7wYC0Q1i6pMCRHq4um82m+VGWCUcuibAIrkBcGGlG86SEANXm4HKhT34inqWpst/iVwY1myDrg6eA8jpnM5GwFaA3v6UOmNQbO9YJqvTHnJ02pV5Tj75tuoXD4y3iGGJfVxIJa0/qQF++KU1YNjsGPlKp8laZ/BtzPhtlr2oY0AVVFmvbWYPQsrBNVoJcWhAvC+KctqF9Xk0CPqAjceWotpDHlQPKF//D7B88lo3D8rUHSa/pqN0R8J02Uzq2wncfhRb5a+JyE/n6ykQr6RIYzk0Qpfrr6DV5b+IME1MZM4kfkRIffzYax0EeIUfq4x5Pvgw2n6c/BCWlYGzdE0178CWBghLQ+ybfZ3sa3Jk5WIGf2+YpWS6I+1TcU= Admin@pc-formatado
```

### 2. Adicionar Chave no GitHub

1. Acesse: **https://github.com/settings/keys**
2. Clique em **"New SSH key"**
3. Preencha:
   - **Title**: `PC Formatado` (ou qualquer nome descritivo)
   - **Key**: Cole a chave SSH completa acima
4. Clique em **"Add SSH key"**

### 3. Testar Conexão SSH

Após adicionar a chave, teste a conexão:

```bash
ssh -T git@github.com
```

Deve mostrar: `Hi regisstedile! You've successfully authenticated...`

### 4. Atualizar Remote para SSH

Se você já configurou o repositório com HTTPS, mude para SSH:

```bash
git remote set-url origin git@github.com:regisstedile/ocr.git
```

Ou se ainda não configurou:

```bash
git remote add origin git@github.com:regisstedile/ocr.git
```

### 5. Enviar para GitHub

Agora você pode fazer push sem precisar de token:

```bash
git push -u origin main
```

## 🎯 Vantagens do SSH

- ✅ Não precisa de token/senha a cada push
- ✅ Mais seguro
- ✅ Mais rápido
- ✅ Configuração única

## ⚠️ Importante

- A chave SSH **pública** pode ser compartilhada (é segura)
- A chave SSH **privada** (`id_rsa`) NUNCA deve ser compartilhada
- Mantenha a chave privada segura no seu PC

## 📝 Resumo dos Comandos

```bash
# 1. Adicionar chave SSH no GitHub (via site)
# https://github.com/settings/keys

# 2. Testar conexão
ssh -T git@github.com

# 3. Configurar remote SSH
git remote set-url origin git@github.com:regisstedile/ocr.git

# 4. Enviar projeto
git init
git add .
git commit -m "Projeto OCRmyPDF"
git branch -M main
git push -u origin main
```

