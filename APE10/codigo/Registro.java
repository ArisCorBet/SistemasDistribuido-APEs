/**
 * Registra todos los mensajes intercambiados y los cuenta por tipo.
 */
public class Registro {
    private final boolean mostrar;
    private int election = 0, ok = 0, coordinator = 0;

    public Registro(boolean mostrar) { this.mostrar = mostrar; }

    public void anotar(Proceso origen, Proceso destino, String tipo) {
        switch (tipo) {
            case "ELECTION" -> election++;
            case "OK" -> ok++;
            case "COORDINATOR" -> coordinator++;
        }
        if (mostrar) {
            System.out.printf("  [%2d] P%d -> P%d : %s%n", total(), origen.getId(), destino.getId(), tipo);
        }
    }

    public void evento(String texto) {
        if (mostrar) System.out.println(texto);
    }

    public int getElection() { return election; }
    public int getOk() { return ok; }
    public int getCoordinator() { return coordinator; }
    public int total() { return election + ok + coordinator; }
}
