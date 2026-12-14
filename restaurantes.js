// Restaurantes da Agenda Cultural SP. Para adicionar um, copie uma linha e mude os dados.
// origem: "lista" (sua lista) ou "dica" (sugestão para conferir). tags: africano, vegano, japones, brasileiro...
// Não coloquei horários nem notas de propósito: mudam toda hora. Use o botão "Ver no Maps".
window.COMER = {
  atualizado: "2026-12-13",
  itens: [
    { id: "suramu", nome: "Suramu", bairro: "Santana", cozinha: "Sushi sem salmão", tags: ["japones"], origem: "lista" },
    { id: "dona-onca", nome: "Bar da Dona Onça", bairro: "Centro (Copan)", cozinha: "Brasileira", tags: ["brasileiro"], origem: "lista" },
    { id: "cuia", nome: "Cuia", bairro: "", cozinha: "", tags: [], origem: "lista" },
    { id: "congolinaria", nome: "Congolinária", bairro: "Sumaré e Penha", cozinha: "Congolesa, vegana", tags: ["africano", "vegano"], origem: "lista", obs: "Av. Prof. Alfonso Bovero, 382. Existe outra unidade na zona leste que pode estar fechada." },
    { id: "manden-baoba", nome: "Manden Baobá", bairro: "Vila Madalena", cozinha: "Africana (Angola, África do Sul e outras)", tags: ["africano"], origem: "lista", obs: "Uma fonte coloca em Vila Madalena e outra na Vila Mariana (R. Capitão Cavalcanti, 33). Confirme no Maps." },
    { id: "biyouz", nome: "Biyou'Z", bairro: "Consolação e República", cozinha: "Vários países africanos (chef camaronesa)", tags: ["africano"], origem: "lista", obs: "Tem mais de uma unidade. Confira a mais perto de você no Maps." },
    { id: "mama-africa", nome: "Mama Africa", bairro: "Tatuapé e Pinheiros", cozinha: "Africana", tags: ["africano"], origem: "lista", obs: "Tem mais de uma unidade. Confira a mais perto de você no Maps." },
    { id: "mocoto", nome: "Mocotó", bairro: "Vila Medeiros", cozinha: "Nordestina", tags: ["brasileiro"], origem: "dica" },
    { id: "casa-de-francisca", nome: "Casa de Francisca", bairro: "Centro", cozinha: "Brasileira, com música ao vivo", tags: ["brasileiro"], origem: "dica" },
    { id: "armazem-do-campo", nome: "Restaurante da Reforma Agrária (Armazém do Campo)", bairro: "Campos Elíseos", cozinha: "Brasileira, alimentos agroecológicos de assentamentos", tags: ["brasileiro"], origem: "dica", obs: "Alameda Nothmann, 806. Segunda a sábado, no almoço. Também é empório, café e espaço cultural, com rodas de samba e debates." },
    { id: "tordesilhas", nome: "Tordesilhas", bairro: "Jardins", cozinha: "Brasileira", tags: ["brasileiro"], origem: "dica" },
    { id: "cora", nome: "Cora", bairro: "", cozinha: "Brasileira", tags: ["brasileiro"], origem: "dica" },
    { id: "amazonia", nome: "Amazônia Casa Brasileira", bairro: "", cozinha: "Ingredientes do Norte", tags: ["brasileiro"], origem: "dica" }    ,
    // Descobertas: vieram de guias da Catraca Livre (2025). Confirme se estão abertos no Maps antes de ir.
    { id: "piuss-bar", nome: "Piuss Bar", bairro: "Bela Vista", cozinha: "Africana", tags: ["africano"], origem: "dica", obs: "R. Santo Antônio, 512." },
    { id: "le-petit-village", nome: "Le Petit Village", bairro: "Vila Buarque", cozinha: "Africana", tags: ["africano"], origem: "dica", obs: "R. Marquês de Itu, 252." },
    { id: "pelenho", nome: "Comida Marroquina de Pelénho", bairro: "Bela Vista", cozinha: "Marroquina", tags: ["africano"], origem: "dica", obs: "R. Santo Antônio, 619." },
    { id: "vhmor", nome: "VHMOR Bistrô", bairro: "República", cozinha: "Vegana: refeições, lanches e doces", tags: ["vegano"], origem: "dica" },
    { id: "pratada", nome: "Pratada SP", bairro: "Vila Buarque", cozinha: "Vegana: feijoada, parmegiana, massas", tags: ["vegano", "brasileiro"], origem: "dica" },
    { id: "pop-vegana", nome: "POP – Comida Vegana Democrática", bairro: "Consolação", cozinha: "Vegana: buffet caseiro, pizzas e hambúrgueres", tags: ["vegano"], origem: "dica" },
    { id: "jaffa", nome: "Jaffa SP", bairro: "Santa Cecília", cozinha: "Vegana, israelense", tags: ["vegano"], origem: "dica" },
    { id: "coruja", nome: "A Coruja Churrascaria Vegana", bairro: "Lapa", cozinha: "Vegana: churrasco vegano", tags: ["vegano", "brasileiro"], origem: "dica" },
    { id: "tau", nome: "Tau Cozinha", bairro: "Vila Madalena", cozinha: "Vegana, referências francesas e japonesas", tags: ["vegano"], origem: "dica" },
    { id: "casa-raw", nome: "Casa Raw", bairro: "Perdizes", cozinha: "Vegana criativa, sem glúten", tags: ["vegano"], origem: "dica" },
    { id: "salad-days", nome: "Salad Days", bairro: "Paraíso", cozinha: "Vegana: hambúrgueres, fritas e feijoada aos sábados", tags: ["vegano", "brasileiro"], origem: "dica" },
    { id: "rato-rosa", nome: "Rato Rosa", bairro: "República", cozinha: "Pizzaria vegana", tags: ["vegano"], origem: "dica" },
    { id: "camelia-ododo", nome: "Camélia Òdòdó", bairro: "Vila Madalena", cozinha: "Orgânica, vegetariana e vegana (chef Bela Gil)", tags: ["vegano", "brasileiro"], origem: "dica" },
    { id: "gopala", nome: "Gopala", bairro: "Cerqueira César e Vila Madalena", cozinha: "Indiana com ingredientes brasileiros, vegetariana e vegana", tags: ["vegano"], origem: "dica" },
    { id: "banana-verde", nome: "Banana Verde", bairro: "Vila Madalena", cozinha: "Vegetariana sofisticada, com opções veganas", tags: ["vegetariano"], origem: "dica" }
  ]
};
