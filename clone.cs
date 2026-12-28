using System.Numerics;
using OpenKogama.Api;

public class ClonePlugin : IPlugin
{
    const int Clones = 1;

    public void Load(IServer server)
    {
        server.AddCommand("clone", (player, words) => Clone(player));
    }

    void Clone(IPlayer player)
    {
        if (player.Position is not Vector3 me) return;

        for (int i = 0; i < Clones; i++)
        {
            var place = me + new Vector3(2 + i % 10 * 2, 4, i / 10 * 2);
            player.World.SpawnNpc(player.Name, place, player.Yaw ?? 0, player);
        }
    }
}
