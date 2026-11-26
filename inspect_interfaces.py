
import inspect

from bkt_model import BKTParams, BKTTracker
from pedagogical_supervisor import PedagogicalSupervisor


def show_method(title, method):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)
    print(inspect.getsource(method))


print("\nBKT PARAMETERS")
print(inspect.signature(BKTParams))
print(inspect.getsource(BKTParams))

show_method("BKTTracker.__init__", BKTTracker.__init__)
show_method("BKTTracker.get_mastery", BKTTracker.get_mastery)
show_method("BKTTracker.update", BKTTracker.update)

show_method(
    "PedagogicalSupervisor.get_mastery_level",
    PedagogicalSupervisor.get_mastery_level
)

show_method(
    "PedagogicalSupervisor.select_strategy",
    PedagogicalSupervisor.select_strategy
)

print("\nINSPECTION COMPLETE")
