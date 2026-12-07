
<div align="center">

<img src="docs/assets/logo.svg" width="110" alt="Sonora Studio Logo"/>

# Sonora Studio

**Transforme momentos em figurinhas.**

Crie, personalize e exporte figurinhas estáticas, animadas e sonoras para WhatsApp diretamente pelo navegador.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)

![Version](https://img.shields.io/badge/version-2.0.0-84cc16)
![Status](https://img.shields.io/badge/status-in%20development-orange)
![Platform](https://img.shields.io/badge/platform-Web-blue)

[Sobre](#sobre) •
[Funcionalidades](#funcionalidades) •
[Screenshots](#screenshots) •
[Instalação](#instalação) •
[Roadmap](#roadmap)

</div>

---

## Sobre

O **Sonora Studio** é um editor web desenvolvido para simplificar a criação de figurinhas para WhatsApp.

A aplicação permite transformar imagens, GIFs, vídeos e links do YouTube em conteúdos personalizados, oferecendo ferramentas de recorte, edição de texto, enquadramento, substituição de áudio e compressão de arquivos.

O objetivo é centralizar todo o processo de criação em uma interface simples, sem a necessidade de utilizar diversos aplicativos de edição.

## Screenshots

<div align="center">

<img src="docs/screenshots/image.png" width="100%" alt="Sonora Studio - Interface principal"/>

<br/><br/>

<img src="docs/screenshots/image%20copy%202.png" width="49%" alt="Sonora Studio - Interface secundária"/>
<img src="docs/screenshots/image%20copy.png" width="49%" alt="Sonora Studio - Ferramentas"/>

</div>

## Funcionalidades

### Importação de mídia

- Importação de vídeos por links do YouTube.
- Upload de imagens, vídeos e GIFs.
- Extração de quadros de vídeos.
- Processamento local sem necessidade de cadastro.

### Editor

- Recorte de trechos de vídeo.
- Pré-visualização da mídia.
- Adição de textos personalizados.
- Ajuste de tamanho, cor e posição do texto.
- Enquadramento em formato quadrado.
- Preservação de transparência em imagens compatíveis.

### Edição de áudio

- Preservação do áudio original.
- Substituição por arquivos de áudio personalizados.
- Ajuste de volume.
- Remoção de áudio no modo animado.

### Exportação

- Compressão automática de figurinhas.
- Exportação em WebP, PNG e MP4.
- Validação de duração e tamanho.
- Resolução padronizada de 512 × 512 pixels.
- Instruções de importação para o WhatsApp.

## Modos de criação

| Característica | Estática | Animada | Sonora |
|---|:---:|:---:|:---:|
| Imagem estática | ✅ | — | — |
| Animação | — | ✅ | ✅ |
| Áudio | — | — | ✅ |
| Texto personalizado | ✅ | ✅ | ✅ |
| Duração máxima | — | 10s | 5s |
| Resolução | 512×512 | 512×512 | 512×512 |
| Exportação principal | WebP | WebP | MP4 |
| Exportação alternativa | PNG | MP4 | — |
| Limite WebP | 100 KB | 500 KB | — |

### Figurinha estática

Crie figurinhas a partir de imagens JPG, PNG, WebP ou de um quadro específico de um vídeo.

O modo de ajuste de mídia preserva a transparência em imagens compatíveis.

### Figurinha animada

Transforme vídeos ou GIFs em figurinhas animadas sem áudio.

A aplicação realiza ajustes automáticos de qualidade e FPS para respeitar os limites de tamanho do formato WebP.

### Figurinha sonora

Crie vídeos curtos com áudio original ou personalizado, utilizando os codecs H.264 e AAC.

O editor limita a duração a cinco segundos.

> [!IMPORTANT]
> O MP4 exportado é um arquivo intermediário para criação de figurinhas sonoras. A integração direta com a biblioteca de figurinhas do WhatsApp ainda não está implementada.

## Tecnologias

| Tecnologia | Responsabilidade |
|---|---|
| Python | Backend e processamento |
| JavaScript | Interatividade e editor |
| HTML5 | Estrutura da interface |
| CSS3 | Estilização |
| FFmpeg | Processamento de vídeo e áudio |
| FFprobe | Análise de arquivos multimídia |
| Pillow | Processamento de imagens |
| yt-dlp | Importação de vídeos autorizados |
| WebP | Exportação de figurinhas |

## Arquitetura

```mermaid
flowchart TD
    A[Imagem, vídeo ou URL] --> B[Interface Web]
    B --> C[Backend Python]
    C --> D[Processamento de mídia]
    D --> E[FFmpeg / FFprobe]
    D --> F[Pillow]
    E --> G[Exportação]
    F --> G
    G --> H[WebP]
    G --> I[PNG]
    G --> J[MP4]
    H --> K[WhatsApp]
    I --> K
    J --> K
```

A etapa final de criação ou importação da figurinha é realizada pelo usuário no WhatsApp ou em um aplicativo de pacotes compatível.

## Instalação

### Pré-requisitos

Antes de começar, certifique-se de possuir:

- Python
- Git
- FFmpeg
- FFprobe

O Python, FFmpeg e FFprobe devem estar disponíveis no PATH do sistema.

### 1. Clone o repositório

```bash
git clone URL_DO_SEU_REPOSITORIO
cd sonora-studio
```

### 2. Instale as dependências

```bash
python -m pip install -r requirements.txt
```

### 3. Verifique o FFmpeg

```bash
ffmpeg -version
ffprobe -version
```

No Windows, caso não esteja instalado:

```powershell
winget install --id Gyan.FFmpeg -e
```

### 4. Inicie a aplicação

```bash
python server.py
```

### 5. Acesse pelo navegador

```text
http://localhost:8765
```

Na configuração local original, o servidor utiliza o endereço `127.0.0.1`.

## Como utilizar

1. Selecione o modo de criação.
2. Importe uma imagem, vídeo ou link.
3. Selecione o trecho desejado, quando aplicável.
4. Personalize o texto e o enquadramento.
5. Configure o áudio, se necessário.
6. Visualize o resultado.
7. Exporte o arquivo.

A aplicação também possui uma aba **Como usar**, com instruções detalhadas sobre cada modo de criação.

## Integração com WhatsApp

### Figurinhas estáticas e animadas

Transfira o arquivo PNG ou MP4 para a galeria do celular e utilize o criador de figurinhas do WhatsApp.

Os arquivos WebP também podem ser utilizados em aplicativos de gerenciamento de pacotes de figurinhas compatíveis.

### Figurinhas com áudio

1. Exporte o vídeo no modo Sonora.
2. Transfira o MP4 para o celular.
3. Abra o WhatsApp.
4. Acesse Figurinhas → Criar.
5. Selecione o vídeo.
6. Ative o áudio original, quando disponível.
7. Envie a figurinha e adicione aos favoritos.

> [!NOTE]
> A disponibilidade do recurso de criação de figurinhas com áudio depende da versão e da conta do WhatsApp.

> [!WARNING]
> Enviar um MP4 diretamente em uma conversa não o transforma automaticamente em uma figurinha sonora.

### Referências

- [Requisitos de figurinhas do WhatsApp](https://faq.whatsapp.com/1056840314992666/)
- [Repositório oficial de figurinhas do WhatsApp](https://github.com/whatsapp/stickers)
- [Audio Stickers API — Issue #1163](https://github.com/whatsapp/stickers/issues/1163)
- [Disponibilidade de figurinhas sonoras no iOS](https://wabetainfo.com/whatsapp-is-rolling-out-sticker-messages-with-audio-on-ios/)

## Roadmap

### Editor e processamento

- [x] Importação de vídeos por URL
- [x] Upload de imagens e vídeos
- [x] Criação de figurinhas estáticas
- [x] Criação de figurinhas animadas
- [x] Preparação de figurinhas sonoras
- [x] Personalização de texto
- [x] Substituição de áudio
- [x] Compressão automática
- [x] Exportação em múltiplos formatos
- [x] Central de ajuda

### Experiência do usuário

- [ ] Hospedagem pública
- [ ] Otimização da interface mobile
- [ ] Progressive Web App (PWA)
- [ ] Compartilhamento nativo
- [ ] Histórico de figurinhas
- [ ] Biblioteca de figurinhas personalizadas
- [ ] Remoção automática de fundo
- [ ] Múltiplas camadas de texto
- [ ] Efeitos e filtros visuais
- [ ] Pacotes personalizados de figurinhas

### Integrações

- [ ] Entrega de figurinhas por bot oficial
- [ ] Integração direta com WhatsApp
- [ ] Suporte à API oficial de figurinhas sonoras, quando disponível

## Validação

| Teste | Status |
|---|---|
| Exportação de imagens estáticas | ✅ Validado em Linux |
| Extração de quadros de vídeo | ✅ Validado em Linux |
| Adição de texto | ✅ Validado em Linux |
| Exportação WebP animado | ✅ Validado em Linux |
| Exportação MP4 com áudio original | ✅ Validado em Linux |
| Substituição de áudio | ✅ Validado em Linux |
| Dimensões e limites de tamanho | ✅ Validado em Linux |
| Sintaxe JavaScript | ✅ Validado |
| Compatibilidade completa com Windows | ⏳ Pendente |
| Compatibilidade com iOS | ⏳ Pendente |
| Importação no WhatsApp real | ⏳ Pendente |
| Importação de vídeos do YouTube ao vivo | ⏳ Pendente |

## Privacidade e armazenamento

Na execução local, os arquivos processados são armazenados na pasta `media` e podem ser excluídos quando não forem mais necessários.

A aplicação não exige cadastro para utilização local.

Utilize somente conteúdos cuja edição, download e distribuição sejam autorizados. A importação de vídeos por URL está sujeita às restrições das plataformas de origem.

## Contribuições

Sugestões, melhorias e relatos de problemas são bem-vindos.

1. Faça um fork do projeto.
2. Crie uma branch para sua alteração.
3. Realize as modificações.
4. Faça o commit seguindo Conventional Commits.
5. Abra um Pull Request.

## Aviso legal

Sonora Studio é um projeto independente, sem vínculo, afiliação ou endosso do WhatsApp, Meta ou YouTube.

A disponibilidade de funcionalidades de terceiros pode variar conforme atualizações dessas plataformas.

---

<div align="center">

**Sonora Studio**

Transforme momentos em figurinhas.

Desenvolvido por Matheus.

</div>
