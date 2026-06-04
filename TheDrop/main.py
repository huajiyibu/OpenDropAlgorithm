import time
import pygame
from grid import Grid
from astar import AStar
from parser import Parser
from ui import UI
import config

class Simulation:
    def __init__(self):
        """初始化仿真系统"""
        # 初始化网格
        self.grid = Grid()
        # 初始化A*算法
        self.astar = AStar(self.grid)
        # 初始化解析器
        self.parser = Parser(self.grid, self.astar)
        # 初始化UI
        self.ui = UI()
        # 仿真状态
        self.running = True
        self.simulation_running = False
        self.current_time = 0
        self.total_elapsed_time = 0  # 累积运行时间（秒）
        self.last_time = time.time()
        self.simulation_speed = 1.0
    
    def run(self):
        """运行仿真"""
        while self.running:
            # 处理事件
            for event in pygame.event.get():
                result = self.ui.handle_event(event, self.grid, self.parser)
                if result is False:
                    self.running = False
                elif result == "play":
                    self.simulation_running = True
                elif result == "pause":
                    self.simulation_running = False
                elif result == "step":
                    self.step()
                elif result == "reset":
                    self.reset()
                elif result == "load":
                    # 从JSON文件加载命令
                    import json
                    try:
                        with open("commands.json", "r") as f:
                            commands = json.load(f)
                            self.parser.load_json(json.dumps(commands))
                            # 清空UI中的命令列表
                            self.ui.clear_commands()
                            # 将加载的命令添加到UI中
                            for cmd in commands:
                                self.ui.add_command(cmd)
                    except:
                        pass
                elif result == "add_command":
                    # 添加命令
                    current_cmd = self.ui.get_current_command()
                    inputs = self.ui.get_inputs()
                    
                    if current_cmd == "CREATE":
                        if inputs["id"] and inputs["pos_x"] and inputs["pos_y"]:
                            cmd = {
                                "cmd": "CREATE",
                                "id": inputs["id"],
                                "pos": [int(inputs["pos_x"]), int(inputs["pos_y"])]
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    elif current_cmd == "MOVE":
                        if inputs["droplet"] and inputs["target_x"] and inputs["target_y"]:
                            cmd = {
                                "cmd": "MOVE",
                                "droplet": inputs["droplet"],
                                "target": [int(inputs["target_x"]), int(inputs["target_y"])]
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    elif current_cmd == "MERGE":
                        if inputs["droplet1"] and inputs["droplet2"] and inputs["new_id"] and inputs["target_x"] and inputs["target_y"]:
                            cmd = {
                                "cmd": "MERGE",
                                "droplet1": inputs["droplet1"],
                                "droplet2": inputs["droplet2"],
                                "new_id": inputs["new_id"],
                                "target": [int(inputs["target_x"]), int(inputs["target_y"])]
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    elif current_cmd == "REMOVE":
                        if inputs["droplet"]:
                            cmd = {
                                "cmd": "REMOVE",
                                "droplet": inputs["droplet"]
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    elif current_cmd == "SET_CONTAM":
                        if inputs["pos_contam_x"] and inputs["pos_contam_y"] and inputs["level"]:
                            cmd = {
                                "cmd": "SET_CONTAM",
                                "pos": [int(inputs["pos_contam_x"]), int(inputs["pos_contam_y"])],
                                "level": int(inputs["level"])
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    elif current_cmd == "WAIT":
                        if inputs["ms"]:
                            cmd = {
                                "cmd": "WAIT",
                                "ms": int(inputs["ms"])
                            }
                            self.ui.add_command(cmd)
                            self.ui.clear_inputs()
                    
                    # 保存命令到JSON文件
                    commands = self.ui.get_commands()
                    import json
                    with open("commands.json", "w") as f:
                        json.dump(commands, f, indent=2)
                    
                    # 加载命令到解析器
                    self.parser.load_json(json.dumps(commands))
                elif result == "speed":
                    self.simulation_speed = self.ui.get_speed()
            
            # 更新时间
            current_real_time = time.time()
            delta_time = (current_real_time - self.last_time) * 1000  # 转换为毫秒
            self.last_time = current_real_time
            
            # 运行仿真
            if self.simulation_running:
                self.current_time += delta_time * self.simulation_speed
                self.total_elapsed_time += delta_time * self.simulation_speed  # 累积运行时间
                # 按照仿真步长执行
                if self.current_time >= config.SIM_STEP_MS:
                    self.step()
                    self.current_time -= config.SIM_STEP_MS
            
            # 绘制界面
            self.ui.draw(self.grid, self.parser.get_droplets(), self.parser, int(self.total_elapsed_time), self.simulation_speed)
            
            # 控制帧率
            self.ui.clock.tick(60)
        
        # 退出
        self.ui.quit()
    
    def step(self):
        """执行一步仿真"""
        # 从JSON文件加载最新命令，实现动态执行
        import json
        try:
            with open("commands.json", "r") as f:
                commands = json.load(f)
                # 保存当前执行状态
                current_index = self.parser.current_index
                # 加载新命令
                self.parser.load_json(json.dumps(commands))
                # 恢复执行状态，确保继续从当前位置执行
                self.parser.current_index = current_index
        except:
            pass
        
        # 重新计算合并点（如果正在进行合并操作）
        self.recalculate_merge_point()
        
        # 执行解析器步骤
        self.parser.step(int(self.current_time))
        
        # 主动式全局重规划：每次step对所有移动中的液滴重新规划路径
        self.replan_all_droplets()
        
        # 移动液滴
        for droplet in self.parser.get_droplets():
            if droplet.status == "moving":
                # 获取下一步
                next_step = droplet.get_next_step()
                
                # 如果没有下一步了（路径为空），检查是否到达目标
                if next_step is None:
                    if droplet.is_at_target():
                        droplet.status = "finished"
                    else:
                        # 路径为空但未到达目标，触发重规划
                        self.replan_droplet(droplet)
                    continue
                
                # 检查多液滴间距（考虑其他液滴的下一步位置）
                if self.check_droplet_distance(droplet, next_step):
                    # 执行移动
                    droplet.move_next()
                else:
                    # 间距不足，触发重规划
                    self.replan_droplet(droplet)
        
        # 检查是否需要执行合并操作
        self.check_merge()
    
    def recalculate_merge_point(self):
        """重新计算并更新合并点"""
        if not (hasattr(self.parser, 'merge_info') and self.parser.merge_info):
            return
        
        merge_info = self.parser.merge_info
        droplet1_id = merge_info["droplet1"]
        droplet2_id = merge_info["droplet2"]
        new_droplet_id = merge_info["new_id"]
        old_merge_point = merge_info["merge_point"]
        target = merge_info["target"]
        
        if droplet1_id not in self.parser.droplets or droplet2_id not in self.parser.droplets:
            return
        
        droplet1 = self.parser.droplets[droplet1_id]
        droplet2 = self.parser.droplets[droplet2_id]
        
        # 重新计算最优合并点
        new_merge_point = self.parser.find_best_merge_point(droplet1, droplet2, target)
        
        if new_merge_point and new_merge_point != old_merge_point:
            # 更新合并信息
            merge_info["merge_point"] = new_merge_point
            
            # 重新规划两个液滴的路径
            path1 = self.astar.plan(droplet1.get_position(), new_merge_point, [])
            path2 = self.astar.plan(droplet2.get_position(), new_merge_point, [])
            
            if path1 and path2:
                droplet1.set_target(new_merge_point[0], new_merge_point[1])
                droplet1.set_path(path1)
                droplet2.set_target(new_merge_point[0], new_merge_point[1])
                droplet2.set_path(path2)
                self.parser.log.append(f"Recalculated merge point: {old_merge_point} -> {new_merge_point}")
            else:
                self.parser.log.append("Failed to recalculate merge paths")
    
    def check_merge(self):
        """检查并执行液滴合并"""
        if hasattr(self.parser, 'merge_info') and self.parser.merge_info:
            merge_info = self.parser.merge_info
            droplet1_id = merge_info["droplet1"]
            droplet2_id = merge_info["droplet2"]
            new_droplet_id = merge_info["new_id"]
            merge_point = merge_info["merge_point"]
            target = merge_info["target"]
            
            # 检查两个液滴是否都到达了合并点
            if droplet1_id in self.parser.droplets and droplet2_id in self.parser.droplets:
                droplet1 = self.parser.droplets[droplet1_id]
                droplet2 = self.parser.droplets[droplet2_id]
                
                if (droplet1.x, droplet1.y) == merge_point and (droplet2.x, droplet2.y) == merge_point:
                    # 删除原来的两个液滴
                    del self.parser.droplets[droplet1_id]
                    del self.parser.droplets[droplet2_id]
                    
                    # 创建新的液滴
                    from droplet import Droplet
                    new_droplet = Droplet(new_droplet_id, merge_point[0], merge_point[1])
                    self.parser.droplets[new_droplet_id] = new_droplet
                    
                    # 为新液滴规划路径到目标点（不传入任何其他液滴，避免冲突）
                    path = self.astar.plan(merge_point, tuple(target), [])
                    if path:
                        new_droplet.set_target(target[0], target[1])
                        new_droplet.set_path(path)
                        self.parser.log.append(f"Merged {droplet1_id} and {droplet2_id} into {new_droplet_id}, planning path to {target}")
                    elif merge_point == tuple(target):
                        # 合并点就是目标点，液滴已完成
                        new_droplet.set_target(target[0], target[1])
                        new_droplet.status = "finished"
                        self.parser.log.append(f"Merged {droplet1_id} and {droplet2_id} into {new_droplet_id} at target")
                    else:
                        new_droplet.set_status("stuck")
                        self.parser.log.append(f"Path planning failed for merged droplet {new_droplet_id}")
                    
                    # 清除合并信息
                    self.parser.merge_info = None
    
    def replan_droplet(self, droplet):
        """重新规划液滴路径"""
        # 清空当前路径
        droplet.clear_path()
        # 获取目标位置
        target = droplet.get_target()
        if target:
            # 收集其他液滴
            # 如果是合并操作中的液滴，不考虑另一个合并液滴
            other_droplets = []
            for d in self.parser.get_droplets():
                if d.id != droplet.id:
                    # 检查是否是合并操作中的另一个液滴
                    is_merge_partner = False
                    if hasattr(self.parser, 'merge_info') and self.parser.merge_info:
                        merge_info = self.parser.merge_info
                        if (droplet.id == merge_info["droplet1"] and d.id == merge_info["droplet2"]) or \
                           (droplet.id == merge_info["droplet2"] and d.id == merge_info["droplet1"]):
                            is_merge_partner = True
                    if not is_merge_partner:
                        other_droplets.append(d)
            # 重新规划路径
            path = self.astar.plan(droplet.get_position(), target, other_droplets)
            if path:
                droplet.set_path(path)
                droplet.status = "moving"
            else:
                droplet.status = "stuck"
    
    def replan_all_droplets(self):
        """主动式全局重规划：对所有移动中的液滴重新规划路径"""
        moving_droplets = [d for d in self.parser.get_droplets() if d.status == "moving"]
        if not moving_droplets:
            return
        
        # 多次迭代重规划，确保收敛
        for _ in range(3):
            for droplet in moving_droplets:
                if droplet.status != "moving":
                    continue
                
                target = droplet.get_target()
                if not target:
                    continue
                
                # 获取其他液滴（包括移动中的液滴当前位置）
                other_droplets = []
                for d in self.parser.get_droplets():
                    if d.id != droplet.id:
                        # 检查是否是合并操作中的另一个液滴
                        is_merge_partner = False
                        if hasattr(self.parser, 'merge_info') and self.parser.merge_info:
                            merge_info = self.parser.merge_info
                            if (droplet.id == merge_info["droplet1"] and d.id == merge_info["droplet2"]) or \
                               (droplet.id == merge_info["droplet2"] and d.id == merge_info["droplet1"]):
                                is_merge_partner = True
                        if not is_merge_partner:
                            other_droplets.append(d)
                
                # 重新规划路径
                path = self.astar.plan(droplet.get_position(), target, other_droplets)
                if path:
                    droplet.set_path(path)
                else:
                    droplet.status = "stuck"
                    self.parser.log.append(f"Droplet {droplet.id} path planning failed")
    
    def check_droplet_distance(self, droplet, next_pos):
        """检查液滴间距"""
        for other_droplet in self.parser.get_droplets():
            if other_droplet.id != droplet.id:
                # 检查是否是合并操作中的两个液滴
                is_merge_operation = False
                if hasattr(self.parser, 'merge_info') and self.parser.merge_info:
                    merge_info = self.parser.merge_info
                    if (droplet.id == merge_info["droplet1"] and other_droplet.id == merge_info["droplet2"]) or \
                       (droplet.id == merge_info["droplet2"] and other_droplet.id == merge_info["droplet1"]):
                        is_merge_operation = True
                
                # 如果是合并操作，完全忽略两个液滴之间的距离约束
                if is_merge_operation:
                    continue
                
                # 检查当前位置
                distance = abs(next_pos[0] - other_droplet.x) + abs(next_pos[1] - other_droplet.y)
                if distance < config.MIN_DROPLET_DISTANCE:
                    return False
                # 检查其他液滴的下一步位置
                other_next = other_droplet.get_next_step()
                if other_next:
                    distance = abs(next_pos[0] - other_next[0]) + abs(next_pos[1] - other_next[1])
                    if distance < config.MIN_DROPLET_DISTANCE:
                        return False
        return True
    
    def reset(self):
        """重置仿真"""
        # 重置网格
        self.grid.reset()
        # 重置解析器
        self.parser.reset()
        # 清空命令列表
        self.ui.clear_commands()
        # 清空commands.json文件
        import json
        with open("commands.json", "w") as f:
            json.dump([], f)
        # 重置时间
        self.current_time = 0
        self.total_elapsed_time = 0
        self.last_time = time.time()
        # 停止仿真
        self.simulation_running = False

if __name__ == "__main__":
    # 创建并运行仿真
    sim = Simulation()
    sim.run()