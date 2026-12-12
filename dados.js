// Dados da Agenda Cultural SP. Para atualizar todo mês, é só substituir este arquivo.
window.DADOS = {
  atualizado: "2026-12-11",

  // Artistas do seu gosto. O site destaca os shows que têm algum deles.
  gosto: [
    "BK'", "Racionais MC's", "Djonga", "Queens of the Stone Age", "Linkin Park",
    "System of a Down", "Tame Impala", "Marcelo D2", "Kendrick Lamar"
  ],

  // Shows e eventos em São Paulo. data = início (AAAA-MM-DD); fim é opcional; hora é opcional.
  shows: [
    {
      id: "lolla-2027", titulo: "Lollapalooza Brasil 2027", artistas: ["Queens of the Stone Age"],
      data: "2027-03-19", fim: "2027-03-21", local: "Autódromo de Interlagos", bairro: "Interlagos",
      cat: "festival",
      destaque: "Queens of the Stone Age toca no sábado, 20/03, no mesmo dia de The Killers.",
      preco: "Ingressos pela Ticketmaster",
      link: "https://www.lollapaloozabr.com", fonte: "Rolling Stone Brasil"
    },
    {
      id: "ensaios-anhembi-geral", titulo: "Ensaios técnicos das escolas de samba (calendário completo)", artistas: [],
      data: "2026-12-19", fim: "2027-01-24", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "samba", preco: "Gratuito",
      destaque: "32 escolas ensaiam no Anhembi entre dezembro e janeiro. Abaixo, as datas que consegui confirmar.",
      link: "https://www.gazetasp.com.br/entretenimento/carnaval-sp-2027-liga-sp-define-datas-dos-ensaios-tecnicos-gratuitos-no-anhembi-veja-o-calendario/", fonte: "Gazeta SP"
    },
    {
      id: "ensaio-mancha-verde", titulo: "Ensaio técnico: Mancha Verde", artistas: [],
      data: "2027-01-08", hora: "21:30", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "samba", preco: "Gratuito",
      link: "https://www.dci.com.br/dci-sp/ensaios-tecnicos-carnaval-sp-2027-veja-quando-gavioes-vai-vai-mancha-verde-e-escolas-ensaiam-no-anhembi/", fonte: "DCI"
    },
    {
      id: "ensaio-dom-bosco", titulo: "Ensaio técnico: Dom Bosco de Itaquera", artistas: [],
      data: "2027-01-09", hora: "17:30", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "samba", preco: "Gratuito",
      link: "https://www.dci.com.br/dci-sp/ensaios-tecnicos-carnaval-sp-2027-veja-quando-gavioes-vai-vai-mancha-verde-e-escolas-ensaiam-no-anhembi/", fonte: "DCI"
    },
    {
      id: "ensaio-mocidade", titulo: "Ensaio técnico: Mocidade Alegre", artistas: [],
      data: "2027-01-09", hora: "20:45", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "samba", preco: "Gratuito",
      link: "https://www.dci.com.br/dci-sp/ensaios-tecnicos-carnaval-sp-2027-veja-quando-gavioes-vai-vai-mancha-verde-e-escolas-ensaiam-no-anhembi/", fonte: "DCI"
    },
    {
      id: "ensaio-gavioes", titulo: "Ensaio técnico: Gaviões da Fiel", artistas: [],
      data: "2027-01-09", hora: "21:50", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "samba", preco: "Gratuito",
      link: "https://www.dci.com.br/dci-sp/ensaios-tecnicos-carnaval-sp-2027-veja-quando-gavioes-vai-vai-mancha-verde-e-escolas-ensaiam-no-anhembi/", fonte: "DCI"
    },
    {
      id: "baile-eldorado", titulo: "Baile de Carnaval Eldorado", artistas: ["Criolo", "Fabiana Cozza", "Samuca e a Selva"],
      data: "2027-01-23", hora: "18:00", local: "Cine Joia", bairro: "Liberdade",
      cat: "samba", preco: "A partir de R$ 90",
      destaque: "Show inédito de Criolo, Fabiana Cozza e Samuca e a Selva. Das 18h às 23h59.",
      link: "https://catracalivre.com.br/gira/baile-de-pre-carnaval-da-radio-eldorado-reune-show-inedito-de-criolo-fabiana-cozza-e-samuca-e-a-selva/", fonte: "Catraca Livre"
    },
    {
      id: "desfile-acesso2", titulo: "Desfiles do Carnaval SP: Grupo de Acesso II", artistas: [],
      data: "2027-01-30", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "carnaval", preco: "Confira ingressos no site da Liga-SP",
      link: "https://billboard.com.br/?p=191023", fonte: "Billboard Brasil"
    },
    {
      id: "desfile-especial-1", titulo: "Desfiles do Carnaval SP: Grupo Especial (1ª noite)", artistas: [],
      data: "2027-02-05", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "carnaval", preco: "Confira ingressos no site da Liga-SP",
      destaque: "Na lista da noite: Pérola Negra, Vai-Vai, Barroca Zona Sul e Dragões da Real, entre outras.",
      link: "https://billboard.com.br/carnaval-sao-paulo-2027-ordem-desfiles/", fonte: "Billboard Brasil"
    },
    {
      id: "desfile-especial-2", titulo: "Desfiles do Carnaval SP: Grupo Especial (2ª noite)", artistas: [],
      data: "2027-02-06", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "carnaval", preco: "Confira ingressos no site da Liga-SP",
      link: "https://billboard.com.br/carnaval-sao-paulo-2027-ordem-desfiles/", fonte: "Billboard Brasil"
    },
    {
      id: "desfile-acesso1", titulo: "Desfiles do Carnaval SP: Grupo de Acesso I", artistas: [],
      data: "2027-02-07", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "carnaval", preco: "Confira ingressos no site da Liga-SP",
      link: "https://billboard.com.br/?p=191023", fonte: "Billboard Brasil"
    },
    {
      id: "desfile-campeas", titulo: "Desfile das Campeãs", artistas: [],
      data: "2027-02-13", local: "Sambódromo do Anhembi", bairro: "Santana",
      cat: "carnaval", preco: "Confira ingressos no site da Liga-SP",
      link: "https://www.gazetasp.com.br/entretenimento/carnaval-sp-2027-liga-sp-define-datas-dos-ensaios-tecnicos-gratuitos-no-anhembi-veja-o-calendario/", fonte: "Gazeta SP"
    }
  ],

  // Situação de cada artista seu na pesquisa de 11/12/2026.
  radar: [
    { artista: "Queens of the Stone Age", status: "Em São Paulo: Lollapalooza, sábado 20/03/2027, Interlagos.", tem: true },
    { artista: "System of a Down", status: "Show único no Brasil em 15/01/2027, no Maracanã (Rio). Não passa por São Paulo.", tem: false },
    { artista: "BK'", status: "Sem data em SP agora. Próximos: Curitiba em 19/12/2026 e Maracanã (Rio) em 16/01/2027. O último em SP foi em 19/09/2026.", tem: false },
    { artista: "Racionais MC's", status: "Não achei data futura em SP nesta pesquisa.", tem: false },
    { artista: "Djonga", status: "Não achei data futura em SP nesta pesquisa.", tem: false },
    { artista: "Tame Impala", status: "Não achei data futura em SP nesta pesquisa.", tem: false },
    { artista: "Marcelo D2", status: "Não achei data futura em SP nesta pesquisa.", tem: false },
    { artista: "Kendrick Lamar", status: "Sem data em SP. O último show na cidade foi em 30/09/2025, no Allianz Parque.", tem: false },
    { artista: "Linkin Park", status: "Sem data em SP. O último show na cidade foi em 08/11/2025, no Morumbis.", tem: false }
  ],

  museus: [
    { n: "MASP – Museu de Arte de São Paulo", t: "Arte", b: "Avenida Paulista", u: "https://masp.org.br" },
    { n: "Pinacoteca de São Paulo", t: "Arte", b: "Luz", u: "https://pinacoteca.org.br" },
    { n: "Museu da Língua Portuguesa", t: "História e língua", b: "Luz", u: "https://www.museudalinguaportuguesa.org.br" },
    { n: "MIS – Museu da Imagem e do Som", t: "Cinema e imagem", b: "Jardim Europa", u: "https://mis-sp.org.br" },
    { n: "Museu do Ipiranga", t: "História", b: "Ipiranga", u: "https://museudoipiranga.org.br" },
    { n: "MAM – Museu de Arte Moderna", t: "Arte", b: "Parque Ibirapuera", u: "https://mam.org.br" },
    { n: "Museu Afro Brasil Emanoel Araujo", t: "Arte e história", b: "Parque Ibirapuera", u: "https://museuafrobrasil.org.br" },
    { n: "Museu do Futebol", t: "Esporte", b: "Pacaembu", u: "https://museudofutebol.org.br" },
    { n: "Catavento Cultural e Educacional", t: "Ciência", b: "Centro", u: "https://cataventocultural.org.br" },
    { n: "Itaú Cultural", t: "Arte e tecnologia", b: "Avenida Paulista", u: "https://www.itaucultural.org.br" }
  ],

  cinemas: [
    { n: "Ingresso.com", d: "Todos os cinemas e sessões de São Paulo", u: "https://www.ingresso.com" },
    { n: "Cinemark", d: "Programação e sessões nas unidades de SP", u: "https://www.cinemark.com.br" },
    { n: "Cinépolis", d: "Programação e sessões nas unidades de SP", u: "https://www.cinepolis.com.br" },
    { n: "Espaço Itaú de Cinema", d: "Cinema de arte e filmes fora do circuito", u: "https://www.espacoitaucinemas.com.br" },
    { n: "MIS – Museu da Imagem e do Som", d: "Mostras e ciclos de cinema", u: "https://mis-sp.org.br" }
  ]
};
