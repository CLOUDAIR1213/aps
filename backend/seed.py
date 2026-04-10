"""Seed script - populates the APS database with realistic demo data.

Usage:
    cd backend
    python seed.py
"""

import asyncio
import os
import sys
sys.path.insert(0, ".")

from app.database import init_db, async_session_factory, engine
from app.models.machine import Machine
from app.models.order import Order, OrderItem
from app.models.process import ProcessDef, ProcessRoute


async def seed():
    # Always create tables
    await init_db()

    db_file = "aps.db"
    if os.path.exists(db_file):
        print(f"Database exists at {db_file}")

    async with async_session_factory() as db:
        # Check if already seeded
        try:
            from sqlalchemy import select as sa_select
            result = await db.execute(sa_select(Machine))
            if result.scalars().first():
                print("Database already seeded. Use --force to reseed.")
                if "--force" in sys.argv:
                    from app.models.schedule import ScheduledOperation
                    from app.models.process import ProcessRoute as PR
                    for m in (await db.execute(sa_select(Machine))).scalars().all():
                        await db.delete(m)
                    await db.commit()
                else:
                    return
        except Exception:
            pass  # Tables not created yet or empty

        await init_db()

        # === Machines ===
        machines = [
            Machine(name="CNC车床-01", machine_type="CNC车床", status="active"),
            Machine(name="CNC车床-02", machine_type="CNC车床", status="active"),
            Machine(name="铣床-01", machine_type="铣床", status="active"),
            Machine(name="铣床-02", machine_type="铣床", status="active"),
            Machine(name="磨床-01", machine_type="磨床", status="active"),
            Machine(name="钻床-01", machine_type="钻床", status="active"),
        ]
        db.add_all(machines)
        await db.commit()
        for m in machines:
            await db.refresh(m)

        print(f"Added {len(machines)} machines")

        # === Process Definitions ===
        process_defs = [
            ProcessDef(name="下料", description="原材料切割下料"),
            ProcessDef(name="CNC车削", description="CNC车床车削加工"),
            ProcessDef(name="铣削", description="铣床铣削加工"),
            ProcessDef(name="钻孔", description="钻床钻孔/攻丝"),
            ProcessDef(name="磨削", description="磨床精磨"),
            ProcessDef(name="热处理", description="淬火/回火等热处理"),
            ProcessDef(name="表面处理", description="镀层/喷涂等表面处理"),
            ProcessDef(name="检验", description="最终质量检验"),
        ]
        db.add_all(process_defs)
        await db.commit()
        for p in process_defs:
            await db.refresh(p)

        print(f"Added {len(process_defs)} process definitions")

        # === Orders ===
        # Order 1: 传动轴组件
        items_t1 = [
            OrderItem(name="传动轴-Φ40", quantity=20, material="45#钢", status="confirmed"),
            OrderItem(name="轴承座", quantity=15, material="HT200", status="confirmed"),
            OrderItem(name="端盖", quantity=20, material="45#钢", status="confirmed"),
        ]
        order1 = Order(name="传动轴组件加工", customer="北方重工集团", priority=1, items=items_t1)

        # Order 2: 液压阀体
        items_t2 = [
            OrderItem(name="阀体主体", quantity=10, material="HT300", status="confirmed"),
            OrderItem(name="阀芯", quantity=10, material="20CrMnTi", status="confirmed"),
        ]
        order2 = Order(name="液压阀体批量", customer="华东液压科技", priority=2, items=items_t2)

        # Order 3: 法兰盘
        items_t3 = [
            OrderItem(name="法兰盘-Φ200", quantity=30, material="Q345", status="draft"),
            OrderItem(name="法兰盘-Φ150", quantity=25, material="Q345", status="draft"),
        ]
        order3 = Order(name="法兰盘定制", customer="船舶动力配件", priority=1, items=items_t3)

        # Order 4: 精密齿轮
        items_t4 = [
            OrderItem(name="齿轮-Z40", quantity=50, material="20CrMnTi", status="draft"),
            OrderItem(name="齿轮-Z60", quantity=40, material="20CrMnTi", status="draft"),
        ]
        order4 = Order(name="精密齿轮组", customer="减速机有限公司", priority=3, items=items_t4)

        # Order 5: 模具镶件
        items_t5 = [
            OrderItem(name="镶件-A型", quantity=8, material="Cr12MoV", status="confirmed"),
        ]
        order5 = Order(name="模具镶件急单", customer="精密模具厂", priority=1, items=items_t5)

        db.add_all([order1, order2, order3, order4, order5])
        await db.commit()

        # Refresh all items
        all_items = items_t1 + items_t2 + items_t3 + items_t4 + items_t5
        for item in all_items:
            await db.refresh(item)

        print(f"Added {5} orders with items")

        routes_t1 = [
            ProcessRoute(order_item_id=items_t1[0].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=10),
            ProcessRoute(order_item_id=items_t1[0].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=25, setup_time=30),
            ProcessRoute(order_item_id=items_t1[0].id, process_def_id=process_defs[4].id, sequence=30,
                         eligible_machines=[machines[4].id], duration_per_unit=15, setup_time=20),
            ProcessRoute(order_item_id=items_t1[0].id, process_def_id=process_defs[7].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 1, Item 2: 轴承座
        # 下料 → 铣削 → 钻孔 → 检验
        routes_t2 = [
            ProcessRoute(order_item_id=items_t1[1].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=8, setup_time=10),
            ProcessRoute(order_item_id=items_t1[1].id, process_def_id=process_defs[2].id, sequence=20,
                         eligible_machines=[machines[2].id, machines[3].id], duration_per_unit=20, setup_time=25),
            ProcessRoute(order_item_id=items_t1[1].id, process_def_id=process_defs[3].id, sequence=30,
                         eligible_machines=[machines[5].id], duration_per_unit=10, setup_time=15),
            ProcessRoute(order_item_id=items_t1[1].id, process_def_id=process_defs[7].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=5),
        ]

        # Order 1, Item 3: 端盖
        # 下料 → CNC车削 → 钻孔 → 检验
        routes_t3 = [
            ProcessRoute(order_item_id=items_t1[2].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=4, setup_time=10),
            ProcessRoute(order_item_id=items_t1[2].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=18, setup_time=20),
            ProcessRoute(order_item_id=items_t1[2].id, process_def_id=process_defs[3].id, sequence=30,
                         eligible_machines=[machines[5].id], duration_per_unit=8, setup_time=10),
            ProcessRoute(order_item_id=items_t1[2].id, process_def_id=process_defs[7].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 2, Item 1: 阀体主体
        routes_t4 = [
            ProcessRoute(order_item_id=items_t2[0].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=10, setup_time=15),
            ProcessRoute(order_item_id=items_t2[0].id, process_def_id=process_defs[2].id, sequence=20,
                         eligible_machines=[machines[2].id, machines[3].id], duration_per_unit=35, setup_time=30),
            ProcessRoute(order_item_id=items_t2[0].id, process_def_id=process_defs[3].id, sequence=30,
                         eligible_machines=[machines[5].id], duration_per_unit=15, setup_time=20),
            ProcessRoute(order_item_id=items_t2[0].id, process_def_id=process_defs[6].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=10, setup_time=15),
            ProcessRoute(order_item_id=items_t2[0].id, process_def_id=process_defs[7].id, sequence=50,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=5),
        ]

        # Order 2, Item 2: 阀芯
        routes_t5 = [
            ProcessRoute(order_item_id=items_t2[1].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=10),
            ProcessRoute(order_item_id=items_t2[1].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=20, setup_time=25),
            ProcessRoute(order_item_id=items_t2[1].id, process_def_id=process_defs[4].id, sequence=30,
                         eligible_machines=[machines[4].id], duration_per_unit=12, setup_time=15),
            ProcessRoute(order_item_id=items_t2[1].id, process_def_id=process_defs[6].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=8, setup_time=10),
            ProcessRoute(order_item_id=items_t2[1].id, process_def_id=process_defs[7].id, sequence=50,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 3, Item 1: 法兰盘-Φ200
        routes_t6 = [
            ProcessRoute(order_item_id=items_t3[0].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=6, setup_time=10),
            ProcessRoute(order_item_id=items_t3[0].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=22, setup_time=25),
            ProcessRoute(order_item_id=items_t3[0].id, process_def_id=process_defs[3].id, sequence=30,
                         eligible_machines=[machines[5].id], duration_per_unit=12, setup_time=15),
            ProcessRoute(order_item_id=items_t3[0].id, process_def_id=process_defs[7].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 3, Item 2: 法兰盘-Φ150
        routes_t7 = [
            ProcessRoute(order_item_id=items_t3[1].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=10),
            ProcessRoute(order_item_id=items_t3[1].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=18, setup_time=20),
            ProcessRoute(order_item_id=items_t3[1].id, process_def_id=process_defs[3].id, sequence=30,
                         eligible_machines=[machines[5].id], duration_per_unit=10, setup_time=12),
            ProcessRoute(order_item_id=items_t3[1].id, process_def_id=process_defs[7].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 4, Item 1: 齿轮-Z40
        routes_t8 = [
            ProcessRoute(order_item_id=items_t4[0].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=10),
            ProcessRoute(order_item_id=items_t4[0].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=15, setup_time=20),
            ProcessRoute(order_item_id=items_t4[0].id, process_def_id=process_defs[5].id, sequence=30,
                         eligible_machines=[m.id for m in machines], duration_per_unit=30, setup_time=60),
            ProcessRoute(order_item_id=items_t4[0].id, process_def_id=process_defs[4].id, sequence=40,
                         eligible_machines=[machines[4].id], duration_per_unit=10, setup_time=15),
            ProcessRoute(order_item_id=items_t4[0].id, process_def_id=process_defs[7].id, sequence=50,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 4, Item 2: 齿轮-Z60
        routes_t9 = [
            ProcessRoute(order_item_id=items_t4[1].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=4, setup_time=10),
            ProcessRoute(order_item_id=items_t4[1].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=20, setup_time=25),
            ProcessRoute(order_item_id=items_t4[1].id, process_def_id=process_defs[5].id, sequence=30,
                         eligible_machines=[m.id for m in machines], duration_per_unit=30, setup_time=60),
            ProcessRoute(order_item_id=items_t4[1].id, process_def_id=process_defs[4].id, sequence=40,
                         eligible_machines=[machines[4].id], duration_per_unit=12, setup_time=15),
            ProcessRoute(order_item_id=items_t4[1].id, process_def_id=process_defs[7].id, sequence=50,
                         eligible_machines=[m.id for m in machines], duration_per_unit=3, setup_time=5),
        ]

        # Order 5, Item 1: 镶件-A型
        routes_t10 = [
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[0].id, sequence=10,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=10),
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[1].id, sequence=20,
                         eligible_machines=[machines[0].id, machines[1].id], duration_per_unit=30, setup_time=20),
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[2].id, sequence=30,
                         eligible_machines=[machines[2].id, machines[3].id], duration_per_unit=25, setup_time=20),
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[5].id, sequence=40,
                         eligible_machines=[m.id for m in machines], duration_per_unit=30, setup_time=45),
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[4].id, sequence=50,
                         eligible_machines=[machines[4].id], duration_per_unit=20, setup_time=20),
            ProcessRoute(order_item_id=items_t5[0].id, process_def_id=process_defs[7].id, sequence=60,
                         eligible_machines=[m.id for m in machines], duration_per_unit=5, setup_time=5),
        ]

        all_routes = (routes_t1 + routes_t2 + routes_t3 + routes_t4 + routes_t5
                      + routes_t6 + routes_t7 + routes_t8 + routes_t9 + routes_t10)
        db.add_all(all_routes)
        await db.commit()

        print(f"Added {len(all_routes)} process routes")
        print("\n=== Seed complete! ===")
        print(f"  5 orders with 10 items")
        print(f"  {len(machines)} machines")
        print(f"  {len(process_defs)} process types")
        print(f"  {len(all_routes)} process routes")
        print("\nStart the server with: cd backend && python run.py")
        print("Then open frontend/index.html in your browser")


if __name__ == "__main__":
    asyncio.run(seed())
