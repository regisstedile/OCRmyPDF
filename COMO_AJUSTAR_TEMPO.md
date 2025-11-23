# Como Ajustar o Tempo de Detecção de Arquivos

## 📝 Configurações Disponíveis

No arquivo `config.py`, na seção `WATCHER_CONFIG`, você pode ajustar os seguintes parâmetros:

```python
WATCHER_CONFIG = {
    # Tempos de espera para detecção de arquivos
    'file_check_delay': 0.5,      # Tempo inicial de espera (segundos)
    'file_check_interval': 0.3,   # Intervalo entre tentativas (segundos)
    'max_check_attempts': 10,     # Número máximo de tentativas
    'file_ready_wait': 1.0,       # Tempo de espera após detecção (segundos)
}
```

## ⚙️ O que cada parâmetro faz:

### `file_check_delay` (0.5 segundos)
- **O que é**: Tempo de espera inicial antes de começar a verificar o arquivo
- **Quando aumentar**: Se arquivos grandes demoram para ser copiados
- **Recomendado**: 0.5 - 2.0 segundos

### `file_check_interval` (0.3 segundos)
- **O que é**: Tempo entre cada tentativa de verificar se o arquivo está pronto
- **Quando aumentar**: Se o sistema está muito lento
- **Recomendado**: 0.3 - 1.0 segundos

### `max_check_attempts` (10 tentativas)
- **O que é**: Quantas vezes o sistema tenta verificar se o arquivo está pronto
- **Quando aumentar**: Se arquivos grandes demoram muito para ser copiados
- **Recomendado**: 10 - 20 tentativas

### `file_ready_wait` (1.0 segundo)
- **O que é**: Tempo de espera adicional após o evento de criação ser detectado
- **Quando aumentar**: Se arquivos são detectados antes de estarem completamente escritos
- **Recomendado**: 0.5 - 3.0 segundos

## 🎯 Exemplos de Configuração

### Detecção Rápida (arquivos pequenos)
```python
'file_check_delay': 0.2,
'file_check_interval': 0.2,
'max_check_attempts': 5,
'file_ready_wait': 0.5,
```
**Tempo total máximo**: ~1.5 segundos

### Detecção Normal (padrão)
```python
'file_check_delay': 0.5,
'file_check_interval': 0.3,
'max_check_attempts': 10,
'file_ready_wait': 1.0,
```
**Tempo total máximo**: ~4.5 segundos

### Detecção Lenta (arquivos grandes)
```python
'file_check_delay': 2.0,
'file_check_interval': 0.5,
'max_check_attempts': 20,
'file_ready_wait': 3.0,
```
**Tempo total máximo**: ~15 segundos

## 📊 Cálculo do Tempo Total

Tempo máximo de espera = `file_ready_wait` + `file_check_delay` + (`file_check_interval` × `max_check_attempts`)

**Exemplo (padrão)**:
- 1.0 + 0.5 + (0.3 × 10) = 4.5 segundos

## 🔧 Como Aplicar

1. Edite o arquivo `config.py`
2. Modifique os valores em `WATCHER_CONFIG`
3. Reinicie o watchdog:
   ```powershell
   # Parar processos existentes
   Get-Process python | Stop-Process -Force
   
   # Iniciar novamente
   python ocr_watcher.py
   ```

## ⚠️ Dicas

- **Arquivos pequenos (< 1MB)**: Use valores menores para detecção rápida
- **Arquivos grandes (> 10MB)**: Aumente os valores para dar tempo de cópia
- **Rede lenta**: Aumente `file_ready_wait` e `max_check_attempts`
- **Sistema rápido**: Diminua os valores para resposta mais rápida

## 🐛 Troubleshooting

### Arquivo não detectado imediatamente
- Aumente `file_ready_wait` para 2.0 ou 3.0 segundos

### Arquivo detectado mas erro ao processar
- Aumente `max_check_attempts` para 15 ou 20
- Aumente `file_check_interval` para 0.5 ou 1.0

### Detecção muito lenta
- Diminua todos os valores pela metade
- Reduza `file_ready_wait` para 0.5 segundos

