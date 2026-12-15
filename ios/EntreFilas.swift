import SwiftUI

@main
struct EntreFilas: App {
    @State private var partida = 0
    private let exemplos = [
        (nome: "Elise", tempo: "42:33", kda: "10 / 8 / 7", farm: 225, vitoria: false),
        (nome: "Kha’Zix", tempo: "31:20", kda: "8 / 3 / 12", farm: 199, vitoria: true)
    ]

    var body: some Scene {
        WindowGroup {
            let jogo = exemplos[partida]
            let ouro = Color(red: 0.78, green: 0.67, blue: 0.43)
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    Text("Entre filas").font(.custom("BeaufortforLOL-Bold", size: 36))
                    Picker("Partida", selection: $partida) {
                        ForEach(exemplos.indices, id: \.self) { i in
                            Text(exemplos[i].nome).tag(i)
                        }
                    }.pickerStyle(.segmented)
                    VStack(alignment: .leading, spacing: 16) {
                        Text(jogo.vitoria ? "VITÓRIA" : "DERROTA")
                            .font(.caption.bold()).tracking(2)
                            .foregroundStyle(jogo.vitoria ? Color.mint : Color.pink)
                        Text(jogo.nome).font(.custom("BeaufortforLOL-Bold", size: 28))
                        Text("Selva · \(jogo.tempo)").foregroundStyle(.secondary)
                        Divider().overlay(ouro)
                        LabeledContent("Abates / Mortes / Assist.", value: jogo.kda)
                        LabeledContent("Farm", value: String(jogo.farm))
                    }
                    .monospacedDigit().padding(20)
                    .background(Color(red: 0.067, green: 0.106, blue: 0.153))
                    .overlay(Rectangle().stroke(ouro.opacity(0.5)))
                    Label("Partidas de demonstração", systemImage: "info.circle")
                        .font(.footnote).foregroundStyle(.secondary)
                }.padding(20)
            }
            .background(Color(red: 0.035, green: 0.059, blue: 0.09).ignoresSafeArea())
            .foregroundStyle(Color(red: 0.94, green: 0.90, blue: 0.82))
            .preferredColorScheme(.dark)
        }
    }
}
