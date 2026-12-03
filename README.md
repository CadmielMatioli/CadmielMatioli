<p align="center">
  <img src="assets/banner.svg" alt="Cadmiel Matioli Donato — Engenheiro de Software Full Stack · PHP/Laravel, Python & AWS" width="100%">
</p>

<p align="center">
  <a href="https://cadmiel.donatoti.com.br"><img src="https://img.shields.io/badge/Portf%C3%B3lio-cadmiel.donatoti.com.br-7c3aed?style=for-the-badge" alt="Portfólio"></a>
  <a href="https://www.linkedin.com/in/cadmielmatioli"><img src="https://img.shields.io/badge/LinkedIn-cadmielmatioli-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://donatoti.com.br"><img src="https://img.shields.io/badge/Grupo_DonatoTI-donatoti.com.br-f97316?style=for-the-badge" alt="Grupo DonatoTI"></a>
  <a href="mailto:cadmatioli@gmail.com"><img src="https://img.shields.io/badge/E--mail-cadmatioli%40gmail.com-db2777?style=for-the-badge&logo=gmail&logoColor=white" alt="E-mail"></a>
</p>

## Sobre mim

Engenheiro de Software com **7 anos de experiência**, atuando de ponta a ponta: da decisão de arquitetura e da modelagem de dados à esteira de CI/CD e à operação em produção. Especialista em **PHP/Laravel**, com forte atuação em **Python aplicado a dados**: sistemas multi-tenant, pipelines (PySpark, Prefect) e camadas analíticas.

- 🏢 **Hoje:** Analista de P&D no **Sistema Fiep — SENAI/ISI**, desenvolvendo soluções sob demanda para clientes.
- 🚀 **Em paralelo:** fundador do **[Grupo DonatoTI](https://donatoti.com.br)**, onde construo e opero meus próprios produtos.
- 🎓 Mestrando em Informática (UTFPR) · Bacharel em Engenharia de Software.
- 📍 Londrina, PR, Brasil.

<table>
  <tr>
    <td align="center" width="25%"><h3>7+</h3>anos de experiência</td>
    <td align="center" width="25%"><h3>72 mi</h3>empresas processadas todo mês</td>
    <td align="center" width="25%"><h3>−94%</h3>de armazenamento num redesenho de arquitetura</td>
    <td align="center" width="25%"><h3>6</h3>produtos próprios no ar</td>
  </tr>
</table>

## 📂 Projetos em destaque

Produtos do **[Grupo DonatoTI](https://donatoti.com.br)** e projetos que eu projetei, desenvolvi e mantenho em produção:

<table>
  <tr>
    <td width="50%"><a href="https://infodados.donatoti.com.br"><img src="assets/projects/infodados.svg" alt="InfoDados" width="100%"></a></td>
    <td width="50%"><a href="https://cadmiel.donatoti.com.br"><img src="assets/projects/pipeline-receita.svg" alt="Pipeline da Receita" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://anonimo.donatoti.com.br"><img src="assets/projects/anonimo.svg" alt="Anônimo" width="100%"></a></td>
    <td width="50%"><a href="https://polarcraft.donatoti.com.br"><img src="assets/projects/polar-craft.svg" alt="Polar Craft" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://indica.donatoti.com.br"><img src="assets/projects/indica.svg" alt="Indica" width="100%"></a></td>
    <td width="50%"><a href="https://combinado.donatoti.com.br"><img src="assets/projects/combinado.svg" alt="Combinado" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://finanly.donatoti.com.br"><img src="assets/projects/finanly.svg" alt="Finanly" width="100%"></a></td>
    <td width="50%"><a href="https://naturalorg.donatoti.com.br"><img src="assets/projects/naturalorg.svg" alt="NaturalOrg" width="100%"></a></td>
  </tr>
</table>

<details>
<summary><b>✦ InfoDados: funcionalidades e destaques técnicos</b></summary>
<br>

- Ingere e trata a base pública de empresas da Receita Federal: cerca de 72 milhões de empresas, atualizadas todo mês.
- Segmentação por CNAE, UF, município e situação cadastral, extração em lote, campanhas de e-mail e BI multiempresa.
- Dois motores sobre os mesmos filtros: **PHP** para o preview interativo e **PySpark** para a extração em lote.
- Cobrança por Pix, boleto ou cartão, com o webhook fechado por token (fail-closed).

</details>

<details>
<summary><b>✦ Pipeline da Receita: funcionalidades e destaques técnicos</b></summary>
<br>

- Três gerações de arquitetura: MySQL ajustado à mão → PostgreSQL em arquitetura medalhão (100+ GB) → **ClickHouse com 5,7 GB**, cerca de 94% menos armazenamento.
- Orquestração em **Prefect**, processamento em **PySpark**, armazenamento em **MinIO** e disparo automático pelo **Jenkins**.
- É a base de dados que alimenta o InfoDados.

</details>

<details>
<summary><b>✦ Anônimo: funcionalidades e destaques técnicos</b></summary>
<br>

- Encontra CPF, nomes, endereços e outros dados pessoais no PDF, inclusive escaneado (**OCR**).
- Mostra tudo para a equipe revisar e só então remove o dado de dentro do arquivo: não é uma tarja por cima do texto.
- Antes do download, confere sozinho que nenhum trecho removido sobrou no PDF.
- Aprende com as correções de cada escritório, sem guardar o conteúdo dos documentos.

</details>

<details>
<summary><b>✦ Polar Craft: funcionalidades e destaques técnicos</b></summary>
<br>

- Rede de Minecraft que eu construo e opero sozinho, com Java e Bedrock no mesmo servidor. Nasceu em 2018 como BCL Craft e voltou em 2026 como **Polar Craft**.
- **Infraestrutura:** proxy Velocity e servidores Paper (lobby e survival) em Docker na Oracle Cloud, com backup diário do banco e teste de restauração toda semana.
- **Plugins em Java** mantidos por mim para o proxy, incluindo a mensagem de status (MOTD) da rede.
- **Eventos automáticos:** bosses, minigames, evento diário do dragão e pódios atualizados a cada 5 minutos.
- **[Loja da rede](https://polarcraft.donatoti.com.br)** em Laravel 13 + Livewire 4: Pix e cartão via Asaas, painel com 2FA, votação ligada ao jogo e LGPD.

🎮 **Para jogar:** `polarcraft.donatoti.com.br` (Java e Bedrock)

</details>

<details>
<summary><b>✦ Indica: funcionalidades e destaques técnicos</b></summary>
<br>

- Diretório de prestadores de serviço por categoria e cidade, com uma página própria para cada profissional compartilhar.
- Ranking pago e declarado: a plataforma diz abertamente que a ordem da lista é paga.
- Empresas não anunciantes vêm do cadastro público de CNPJ, abaixo dos anúncios e sem posição.
- Três idiomas e remoção de dados a pedido do titular.

</details>

<details>
<summary><b>✦ Combinado: funcionalidades e destaques técnicos</b></summary>
<br>

- Cliente e prestador combinam o serviço dentro da ordem: convite por e-mail, conversa e troca de arquivos.
- Encerramento com dupla confirmação: nenhum lado fecha a ordem sozinho.
- O prestador participa por e-mail, sem precisar criar conta antes.
- Três ordens grátis por mês, sem assinatura.

</details>

<details>
<summary><b>✦ Finanly: funcionalidades e destaques técnicos</b></summary>
<br>

- Gestão financeira pessoal e de pequenos negócios: lançamentos, categorias e acompanhamento de carteira.
- Importação de extrato e planilha, com categorização que aprende com o histórico.
- Assinatura recorrente pelo **Asaas**, com período de teste e troca de plano.

</details>

<details>
<summary><b>✦ NaturalOrg: funcionalidades e destaques técnicos</b></summary>
<br>

- Planejamento da semana, lista de compras e controle da despensa num app só.
- Lê o QR Code da NFC-e e lança os itens da nota direto na despensa, com a data da compra e o ritmo de reposição.
- Funciona sem internet: as mudanças entram numa fila e sincronizam quando a conexão volta.
- Instala no celular como app (**PWA**) e se atualiza sozinho.

</details>

<sub>O código dos produtos é privado; os sistemas estão abertos nos links dos cards.</sub>

## Stack

<p>
  <img src="https://skillicons.dev/icons?i=php,laravel,python,java,nodejs,nestjs,ts,js,react,angular,vue,tailwind&perline=12" alt="PHP, Laravel, Python, Java, Node.js, NestJS, TypeScript, JavaScript, React, Angular, Vue, Tailwind">
</p>
<p>
  <img src="https://skillicons.dev/icons?i=postgres,mysql,mongodb,docker,aws,linux,nginx,jenkins,githubactions,cloudflare&perline=11" alt="PostgreSQL, MySQL, MongoDB, Docker, AWS, Linux, Nginx, Jenkins, GitHub Actions, Cloudflare">
</p>

**Dados:** PySpark · Pandas · Prefect · ClickHouse · MinIO · arquitetura medalhão · Data Lake (S3/Glue/Athena)

**Arquitetura:** multi-tenancy · RBAC/ACL · Clean Architecture · SOLID · testes (PHPUnit/Pest)

## Trajetória

- **Sistema Fiep — SENAI/ISI** · Analista de P&D Pleno, Full Stack · _10/2025 – atual_
- **ClubMed Health Company** · Desenvolvedor Full Stack (Laravel + Angular, AWS) · _2024 – 2025_
- **MKSP (MarketScape)** · Engenheiro de Software · _12/2020 – 08/2023_: respondi sozinho pela engenharia de dois produtos de inteligência comercial.

## 📊 GitHub Analytics

<img src="https://raw.githubusercontent.com/CadmielMatioli/CadmielMatioli/output/stats.svg" alt="Estatísticas do GitHub: contribuições, linguagens e atividade dos últimos 12 meses" width="100%">

## Vamos conversar

Tem um projeto ou uma vaga? Me chame no **[LinkedIn](https://www.linkedin.com/in/cadmielmatioli)**, por **[e-mail](mailto:cadmatioli@gmail.com)** ou peça um orçamento em **[donatoti.com.br](https://donatoti.com.br)**.

<p align="right"><sub><img src="assets/donatoti.svg" width="14" height="14" alt=""> Parte do Grupo DonatoTI</sub></p>
