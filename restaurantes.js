// Restaurantes da Agenda Cultural SP. Para adicionar um, copie uma linha e mude os dados.
// origem: "lista" (s// Restaurantes da Agenda Cultural SP. Para adicionar um, copie uma linha e mude os dados.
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
    { id: "banana-verde", nome: "Banana Verde", bairro: "Vila Madalena", cozinha: "Vegetariana sofisticada, com opções veganas", tags: ["vegetariano"], origem: "dica" },
    // Japonesa e lámen: guias São Paulo Secreto e CNN Brasil. Confirme no Maps antes de ir.
    { id: "issa", nome: "Izakaya Issa", bairro: "Liberdade", cozinha: "Izakaya: takoyaki, okonomiyaki, petiscos do dia", tags: ["japones"], origem: "dica", obs: "R. Barão do Iguape, 89." },
    { id: "kintaro", nome: "Kintaro", bairro: "Liberdade", cozinha: "Comida caseira japonesa", tags: ["japones"], origem: "dica", obs: "R. Thomaz Gonzaga, 57." },
    { id: "sushi-kenzo", nome: "Sushi Kenzo", bairro: "Liberdade", cozinha: "Sushi, sashimi e pratos como uma-jyu e hokkaidon", tags: ["japones"], origem: "dica", obs: "R. Thomaz Gonzaga, 45, loja F." },
    { id: "kidoairaku", nome: "Kidoairaku", bairro: "Liberdade", cozinha: "Izakaya: nasu dengaku, katsu sando, petiscos", tags: ["japones"], origem: "dica", obs: "R. São Joaquim, 381." },
    { id: "deigo", nome: "Deigo", bairro: "Liberdade", cozinha: "Culinária de Okinawa e sushi", tags: ["japones"], origem: "dica", obs: "Praça Almeida Júnior, 25." },
    { id: "kinoshita", nome: "Kinoshita", bairro: "Vila Nova Conceição", cozinha: "Japonesa kappo, sofisticada", tags: ["japones"], origem: "dica" },
    { id: "kan-suke", nome: "Kan Suke", bairro: "Paraíso", cozinha: "Japonesa tradicional, omakase com sushi", tags: ["japones"], origem: "dica" },
    { id: "jun-sakamoto", nome: "Jun Sakamoto", bairro: "Pinheiros", cozinha: "Sushi e menu degustação no balcão", tags: ["japones"], origem: "dica" },
    { id: "oizumi", nome: "Oizumi Sushi", bairro: "Cidade Monções", cozinha: "Sushi em omakase", tags: ["japones"], origem: "dica" },
    { id: "murakami", nome: "Murakami", bairro: "Jardins", cozinha: "Sushi, sashimi, tempura e wagyu", tags: ["japones"], origem: "dica" },
    { id: "kuro", nome: "Kuro", bairro: "Jardins", cozinha: "Sushi grelhado com binchotan, omakase", tags: ["japones"], origem: "dica" },
    { id: "kazuo", nome: "Kazuo", bairro: "Jardim Europa", cozinha: "Sushi e sashimi no balcão, omakase", tags: ["japones"], origem: "dica" },
    { id: "lamen-kazu", nome: "Lámen Kazu", bairro: "Liberdade", cozinha: "Lámen tradicional, com opção vegetariana", tags: ["lamen"], origem: "dica", obs: "R. Thomaz Gonzaga. Os guias divergem no número (51 ou 87). Confirme no Maps." },
    { id: "aska", nome: "Aska Lámen", bairro: "Liberdade", cozinha: "Lámen, considerado o mais antigo de SP", tags: ["lamen"], origem: "dica", obs: "Rua Barão de Iguape ou Galvão Bueno, conforme o guia. Confirme no Maps. Costuma ter fila e não aceita crédito." },
    { id: "ikkousha", nome: "Ikkousha", bairro: "Liberdade", cozinha: "Lámen tonkatsu (caldo de osso de porco), com opção vegetariana", tags: ["lamen"], origem: "dica", obs: "R. Thomaz Gonzaga, 45." },
    { id: "momo-lamen", nome: "Momo Lámen", bairro: "Liberdade", cozinha: "Mais de 10 lámens, macarrão caseiro", tags: ["lamen"], origem: "dica", obs: "R. dos Estudantes." },
    { id: "torico", nome: "Torico", bairro: "Liberdade", cozinha: "Lámen de frango (tori paitan), com opções vegetarianas", tags: ["lamen"], origem: "dica", obs: "R. Thomaz Gonzaga, 110." },
    { id: "jojo", nome: "Jojo Ramen", bairro: "Paraíso", cozinha: "Lámen", tags: ["lamen"], origem: "dica", obs: "R. Dr. Rafael de Barros, 262." },
    { id: "hira", nome: "Hirá Ramen Izakaya", bairro: "Vila Madalena", cozinha: "Lámen e izakaya", tags: ["lamen"], origem: "dica", obs: "R. Fradique Coutinho, 1240." },
    { id: "nara", nome: "Nara Lámen", bairro: "Saúde", cozinha: "Lámen", tags: ["lamen"], origem: "dica", obs: "R. Carneiro da Cunha, 172." },
    { id: "tan-tan", nome: "Tan Tan", bairro: "Pinheiros", cozinha: "Lámen", tags: ["lamen"], origem: "dica", obs: "R. Fradique Coutinho, 153." },
    { id: "misoya", nome: "Misoya Ramen", bairro: "Consolação", cozinha: "Lámen de missô", tags: ["lamen"], origem: "dica", obs: "R. Augusta, 1008." },
    { id: "tamashii", nome: "Tamashii Ramen", bairro: "Pinheiros", cozinha: "Lámen", tags: ["lamen"], origem: "dica", obs: "R. Mourato Coelho, 1168." }
  ]
};
ua lista) ou "dica" (sugestão para conferir). tags: africano, vegano, japones, brasileiro...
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
