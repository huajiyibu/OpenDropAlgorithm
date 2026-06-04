import pygame
import config

class UI:
    def __init__(self):
        """初始化UI"""
        # 初始化Pygame
        pygame.init()
        
        # 设置窗口尺寸
        self.width, self.height = 1280, 720
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("数字微流控动态容错路由仿真")
        
        # 字体设置
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
        # 颜色设置
        self.colors = {
            "background": (240, 240, 240),
            "text": (0, 0, 0),
            "button": (173, 216, 230),
            "button_hover": (135, 206, 235),
            "border": (100, 100, 100)
        }
        
        # 网格画布位置
        self.grid_left = 80
        self.grid_top = 100
        self.grid_width = config.GRID_COLS * config.CELL_SIZE
        self.grid_height = config.GRID_ROWS * config.CELL_SIZE
        
        # 控制面板位置
        self.control_left = self.grid_left + self.grid_width + 40
        self.control_top = 40
        self.control_width = 320
        self.control_height = 640
        
        # 按钮位置和尺寸
        self.buttons = {
            "play": pygame.Rect(self.control_left + 20, self.control_top + 20, 80, 30),
            "pause": pygame.Rect(self.control_left + 110, self.control_top + 20, 80, 30),
            "step": pygame.Rect(self.control_left + 200, self.control_top + 20, 80, 30),
            "reset": pygame.Rect(self.control_left + 20, self.control_top + 70, 80, 30),
            "load": pygame.Rect(self.control_left + 110, self.control_top + 70, 170, 30)
        }
        
        # 速度滑块
        self.speed_slider = {
            "rect": pygame.Rect(self.control_left + 20, self.control_top + 120, 260, 20),
            "handle": pygame.Rect(self.control_left + 20, self.control_top + 115, 10, 30),
            "value": 1.0
        }
        
        # 绝对清洁模式开关
        self.absolutely_clean_switch = {
            "rect": pygame.Rect(self.control_left + 20, self.control_top + 150, 40, 20),
            "enabled": False
        }
        
        # 命令输入区
        self.command_input = {
            "rect": pygame.Rect(self.control_left + 20, self.control_top + 160, 260, 200),
            "commands": [],  # 存储所有命令
            "current_cmd": "CREATE",  # 当前选择的命令类型
            "inputs": {  # 命令参数输入
                "id": "",
                "pos_x": "",
                "pos_y": "",
                "droplet": "",
                "target_x": "",
                "target_y": "",
                "droplet1": "",
                "droplet2": "",
                "new_id": "",
                "pos_contam_x": "",
                "pos_contam_y": "",
                "level": "",
                "ms": ""
            },
            "active_input": None,  # 当前激活的输入字段
            "dropdown_open": False,  # 下拉菜单是否打开
            "cursor_pos": 0,  # 光标位置
            "cursor_blink": True,  # 光标闪烁状态
            "cursor_timer": 0  # 光标闪烁计时器
        }
        
        # 命令类型列表
        self.cmd_types = ["CREATE", "MOVE", "MERGE", "REMOVE", "SET_CONTAM", "WAIT", "ENV"]
        
        # 日志区域
        self.log_area = {
            "rect": pygame.Rect(self.control_left + 20, self.control_top + 380, 260, 150),
            "logs": []
        }
        
        # 数据看板
        self.data_panel = {
            "rect": pygame.Rect(self.control_left + 20, self.control_top + 550, 260, 70)
        }
        
        # 时钟
        self.clock = pygame.time.Clock()
    
    def draw(self, grid, droplets, parser, current_time, simulation_speed):
        """绘制界面"""
        # 填充背景
        self.screen.fill(self.colors["background"])
        
        # 绘制网格
        self.draw_grid(grid, droplets)
        
        # 绘制控制面板
        self.draw_control_panel(parser, current_time, simulation_speed)
        
        # 更新显示
        pygame.display.flip()
    
    def draw_grid(self, grid, droplets):
        """绘制网格"""
        # 绘制网格背景
        pygame.draw.rect(self.screen, (200, 200, 200), 
                        (self.grid_left, self.grid_top, self.grid_width, self.grid_height), 2)
        
        # 绘制列坐标（顶部）
        for x in range(config.GRID_COLS):
            label_x = self.grid_left + x * config.CELL_SIZE + config.CELL_SIZE // 2
            label_y = self.grid_top - 20
            x_label = self.small_font.render(str(x), True, (100, 100, 100))
            x_label_rect = x_label.get_rect(center=(label_x, label_y))
            self.screen.blit(x_label, x_label_rect)
        
        # 绘制行坐标（左侧）
        for y in range(config.GRID_ROWS):
            label_x = self.grid_left - 30
            label_y = self.grid_top + y * config.CELL_SIZE + config.CELL_SIZE // 2
            y_label = self.small_font.render(str(y), True, (100, 100, 100))
            y_label_rect = y_label.get_rect(center=(label_x, label_y))
            self.screen.blit(y_label, y_label_rect)
        
        # 绘制网格单元
        for x in range(config.GRID_COLS):
            for y in range(config.GRID_ROWS):
                # 计算位置
                cell_x = self.grid_left + x * config.CELL_SIZE
                cell_y = self.grid_top + y * config.CELL_SIZE
                
                # 根据状态设置颜色
                status = grid.get_status(x, y)
                if status == 0:  # 正常
                    color = config.COLOR_NORMAL
                elif status == 1:  # 软故障
                    color = config.COLOR_SOFT
                else:  # 硬故障
                    color = config.COLOR_HARD
                
                # 绘制单元格
                pygame.draw.rect(self.screen, color, 
                                (cell_x, cell_y, config.CELL_SIZE, config.CELL_SIZE))
                # 绘制单元格边框
                pygame.draw.rect(self.screen, (100, 100, 100), 
                                (cell_x, cell_y, config.CELL_SIZE, config.CELL_SIZE), 1)
        
        # 液滴颜色列表
        droplet_colors = [
            (0, 0, 255),      # 蓝色
            (255, 0, 0),      # 红色
            (0, 255, 0),      # 绿色
            (255, 255, 0),    # 黄色
            (255, 0, 255),    # 品红
            (0, 255, 255),    # 青色
            (128, 0, 128),    # 紫色
            (255, 165, 0),    # 橙色
            (128, 128, 0),    # 橄榄绿
            (0, 128, 128),    # 蓝绿色
        ]
        
        # 根据液滴ID获取颜色
        def get_droplet_color(droplet_id):
            # 提取液滴ID中的数字部分
            num_part = ''.join([c for c in droplet_id if c.isdigit()])
            if num_part:
                return droplet_colors[int(num_part) % len(droplet_colors)]
            # 默认蓝色
            return droplet_colors[0]
        
        # 绘制液滴路径
        for droplet in droplets:
            path = getattr(droplet, "path", [])
            if path:
                # 获取液滴颜色
                color = get_droplet_color(droplet.id)
                # 绘制规划路径
                points = []
                start_x, start_y = droplet.x, droplet.y
                points.append((self.grid_left + start_x * config.CELL_SIZE + config.CELL_SIZE // 2, 
                              self.grid_top + start_y * config.CELL_SIZE + config.CELL_SIZE // 2))
                
                for (x, y) in path:
                    points.append((self.grid_left + x * config.CELL_SIZE + config.CELL_SIZE // 2, 
                                  self.grid_top + y * config.CELL_SIZE + config.CELL_SIZE // 2))
                
                if len(points) > 1:
                    pygame.draw.lines(self.screen, color, False, points, 2)
            
            # 绘制液滴轨迹（半透明拖尾）
            trail = getattr(droplet, "trail", [])
            if trail:
                color = get_droplet_color(droplet.id)
                for i in range(len(trail) - 1):
                    x1, y1 = trail[i]
                    x2, y2 = trail[i + 1]
                    start = (self.grid_left + x1 * config.CELL_SIZE + config.CELL_SIZE // 2, 
                             self.grid_top + y1 * config.CELL_SIZE + config.CELL_SIZE // 2)
                    end = (self.grid_left + x2 * config.CELL_SIZE + config.CELL_SIZE // 2, 
                           self.grid_top + y2 * config.CELL_SIZE + config.CELL_SIZE // 2)
                    # 创建半透明表面
                    temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                    trail_color = (color[0], color[1], color[2], 100)  # 添加透明度
                    pygame.draw.line(temp_surface, trail_color, start, end, 3)
                    self.screen.blit(temp_surface, (0, 0))
        
        # 绘制液滴
        for droplet in droplets:
            x, y = droplet.x, droplet.y
            # 获取液滴颜色
            color = get_droplet_color(droplet.id)
            # 绘制液滴（圆形）
            center = (self.grid_left + x * config.CELL_SIZE + config.CELL_SIZE // 2, 
                      self.grid_top + y * config.CELL_SIZE + config.CELL_SIZE // 2)
            pygame.draw.circle(self.screen, color, center, config.CELL_SIZE // 3)
            # 绘制液滴ID
            text = self.small_font.render(droplet.id, True, (255, 255, 255))
            text_rect = text.get_rect(center=center)
            self.screen.blit(text, text_rect)
        
        # 检查液滴间距，绘制防融合告警
        for i in range(len(droplets)):
            for j in range(i + 1, len(droplets)):
                d1 = droplets[i]
                d2 = droplets[j]
                distance = abs(d1.x - d2.x) + abs(d1.y - d2.y)
                if distance < config.MIN_DROPLET_DISTANCE:
                    # 绘制告警边框
                    for droplet in [d1, d2]:
                        x, y = droplet.x, droplet.y
                        cell_x = self.grid_left + x * config.CELL_SIZE
                        cell_y = self.grid_top + y * config.CELL_SIZE
                        # 创建半透明表面
                        temp_surface = pygame.Surface((config.CELL_SIZE, config.CELL_SIZE), pygame.SRCALPHA)
                        pygame.draw.rect(temp_surface, config.COLOR_ALERT, 
                                        (0, 0, config.CELL_SIZE, config.CELL_SIZE), 3)
                        self.screen.blit(temp_surface, (cell_x, cell_y))
    
    def draw_control_panel(self, parser, current_time, simulation_speed):
        """绘制控制面板"""
        # 绘制控制面板背景
        pygame.draw.rect(self.screen, (220, 220, 220), 
                        (self.control_left, self.control_top, self.control_width, self.control_height), 2)
        
        # 绘制按钮
        for name, rect in self.buttons.items():
            # 绘制按钮背景
            pygame.draw.rect(self.screen, self.colors["button"], rect)
            # 绘制按钮边框
            pygame.draw.rect(self.screen, self.colors["border"], rect, 2)
            # 绘制按钮文本
            text = self.font.render(name.capitalize(), True, self.colors["text"])
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)
        
        # 绘制速度滑块
        pygame.draw.rect(self.screen, (200, 200, 200), self.speed_slider["rect"])
        pygame.draw.rect(self.screen, self.colors["button"], self.speed_slider["handle"])
        # 绘制速度文本
        speed_text = self.font.render(f"Speed: {simulation_speed:.1f}x", True, self.colors["text"])
        self.screen.blit(speed_text, (self.control_left + 20, self.control_top + 145))
        
        # 绘制命令输入区
        pygame.draw.rect(self.screen, (255, 255, 255), self.command_input["rect"])
        pygame.draw.rect(self.screen, self.colors["border"], self.command_input["rect"], 2)
        
        # 绘制命令类型选择
        y_offset = 165
        cmd_text = self.font.render("Command:", True, self.colors["text"])
        self.screen.blit(cmd_text, (self.control_left + 25, self.control_top + y_offset))
        
        # 绘制命令类型下拉框（整体往右移动18px）
        cmd_rect = pygame.Rect(self.control_left + 112, self.control_top + y_offset - 5, 168, 25)
        pygame.draw.rect(self.screen, (200, 200, 200), cmd_rect)
        pygame.draw.rect(self.screen, self.colors["border"], cmd_rect, 2)
        cmd_text = self.font.render(self.command_input["current_cmd"], True, self.colors["text"])
        self.screen.blit(cmd_text, (self.control_left + 123, self.control_top + y_offset))
        
        # 绘制下拉箭头
        arrow_points = [
            (self.control_left + 288-18, self.control_top + y_offset),
            (self.control_left + 293-18, self.control_top + y_offset + 5),
            (self.control_left + 283-18, self.control_top + y_offset + 5)
        ]
        pygame.draw.polygon(self.screen, self.colors["text"], arrow_points)
        
        # 绘制下拉菜单（如果打开）
        if self.command_input["dropdown_open"]:
            dropdown_rect = pygame.Rect(self.control_left + 112, self.control_top + y_offset + 20, 168, len(self.cmd_types) * 25)
            pygame.draw.rect(self.screen, (255, 255, 255), dropdown_rect)
            pygame.draw.rect(self.screen, self.colors["border"], dropdown_rect, 2)
            
            for i, cmd_type in enumerate(self.cmd_types):
                item_rect = pygame.Rect(self.control_left + 112, self.control_top + y_offset + 20 + i * 25, 168, 25)
                if cmd_type == self.command_input["current_cmd"]:
                    pygame.draw.rect(self.screen, (200, 200, 200), item_rect)
                item_text = self.font.render(cmd_type, True, self.colors["text"])
                self.screen.blit(item_text, (self.control_left + 117, self.control_top + y_offset + 20 + i * 25))
        
        y_offset += 30
        
        # 根据当前命令类型绘制参数输入
        current_cmd = self.command_input["current_cmd"]
        if current_cmd == "CREATE":
            # 绘制id输入
            id_text = self.small_font.render("id:", True, self.colors["text"])
            self.screen.blit(id_text, (self.control_left + 25, self.control_top + y_offset))
            id_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), id_rect)
            pygame.draw.rect(self.screen, self.colors["border"], id_rect, 2)
            id_input = self.command_input["inputs"]["id"]
            id_input_text = self.small_font.render(id_input, True, self.colors["text"])
            self.screen.blit(id_input_text, (self.control_left + 85, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "id" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 85 + self.small_font.size(id_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制pos输入
            pos_text = self.small_font.render("pos:", True, self.colors["text"])
            self.screen.blit(pos_text, (self.control_left + 25, self.control_top + y_offset))
            pos_x_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), pos_x_rect)
            pygame.draw.rect(self.screen, self.colors["border"], pos_x_rect, 2)
            pos_x_input = self.command_input["inputs"]["pos_x"]
            pos_x_input_text = self.small_font.render(pos_x_input, True, self.colors["text"])
            self.screen.blit(pos_x_input_text, (self.control_left + 85, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "pos_x" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 85 + self.small_font.size(pos_x_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            comma_text = self.small_font.render(",", True, self.colors["text"])
            self.screen.blit(comma_text, (self.control_left + 125, self.control_top + y_offset))
            
            pos_y_rect = pygame.Rect(self.control_left + 135, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), pos_y_rect)
            pygame.draw.rect(self.screen, self.colors["border"], pos_y_rect, 2)
            pos_y_input = self.command_input["inputs"]["pos_y"]
            pos_y_input_text = self.small_font.render(pos_y_input, True, self.colors["text"])
            self.screen.blit(pos_y_input_text, (self.control_left + 140, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "pos_y" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 140 + self.small_font.size(pos_y_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
        elif current_cmd == "MOVE":
            # 绘制droplet输入
            droplet_text = self.small_font.render("droplet:", True, self.colors["text"])
            self.screen.blit(droplet_text, (self.control_left + 25, self.control_top + y_offset))
            droplet_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), droplet_rect)
            pygame.draw.rect(self.screen, self.colors["border"], droplet_rect, 2)
            droplet_input = self.command_input["inputs"]["droplet"]
            droplet_input_text = self.small_font.render(droplet_input, True, self.colors["text"])
            self.screen.blit(droplet_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "droplet" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(droplet_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制target输入
            target_text = self.small_font.render("target:", True, self.colors["text"])
            self.screen.blit(target_text, (self.control_left + 25, self.control_top + y_offset))
            target_x_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), target_x_rect)
            pygame.draw.rect(self.screen, self.colors["border"], target_x_rect, 2)
            target_x_input = self.command_input["inputs"]["target_x"]
            target_x_input_text = self.small_font.render(target_x_input, True, self.colors["text"])
            self.screen.blit(target_x_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "target_x" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(target_x_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            comma_text = self.small_font.render(",", True, self.colors["text"])
            self.screen.blit(comma_text, (self.control_left + 145, self.control_top + y_offset))
            
            target_y_rect = pygame.Rect(self.control_left + 155, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), target_y_rect)
            pygame.draw.rect(self.screen, self.colors["border"], target_y_rect, 2)
            target_y_input = self.command_input["inputs"]["target_y"]
            target_y_input_text = self.small_font.render(target_y_input, True, self.colors["text"])
            self.screen.blit(target_y_input_text, (self.control_left + 160, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "target_y" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 160 + self.small_font.size(target_y_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
        elif current_cmd == "MERGE":
            # 绘制droplet1输入
            droplet1_text = self.small_font.render("droplet1:", True, self.colors["text"])
            self.screen.blit(droplet1_text, (self.control_left + 25, self.control_top + y_offset))
            droplet1_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), droplet1_rect)
            pygame.draw.rect(self.screen, self.colors["border"], droplet1_rect, 2)
            droplet1_input = self.command_input["inputs"]["droplet1"]
            droplet1_input_text = self.small_font.render(droplet1_input, True, self.colors["text"])
            self.screen.blit(droplet1_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "droplet1" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(droplet1_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制droplet2输入
            droplet2_text = self.small_font.render("droplet2:", True, self.colors["text"])
            self.screen.blit(droplet2_text, (self.control_left + 25, self.control_top + y_offset))
            droplet2_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), droplet2_rect)
            pygame.draw.rect(self.screen, self.colors["border"], droplet2_rect, 2)
            droplet2_input = self.command_input["inputs"]["droplet2"]
            droplet2_input_text = self.small_font.render(droplet2_input, True, self.colors["text"])
            self.screen.blit(droplet2_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "droplet2" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(droplet2_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制new_id输入
            new_id_text = self.small_font.render("new_id:", True, self.colors["text"])
            self.screen.blit(new_id_text, (self.control_left + 25, self.control_top + y_offset))
            new_id_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), new_id_rect)
            pygame.draw.rect(self.screen, self.colors["border"], new_id_rect, 2)
            new_id_input = self.command_input["inputs"]["new_id"]
            new_id_input_text = self.small_font.render(new_id_input, True, self.colors["text"])
            self.screen.blit(new_id_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "new_id" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(new_id_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制target输入
            target_text = self.small_font.render("target:", True, self.colors["text"])
            self.screen.blit(target_text, (self.control_left + 25, self.control_top + y_offset))
            target_x_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), target_x_rect)
            pygame.draw.rect(self.screen, self.colors["border"], target_x_rect, 2)
            target_x_input = self.command_input["inputs"]["target_x"]
            target_x_input_text = self.small_font.render(target_x_input, True, self.colors["text"])
            self.screen.blit(target_x_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "target_x" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(target_x_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            comma_text = self.small_font.render(",", True, self.colors["text"])
            self.screen.blit(comma_text, (self.control_left + 145, self.control_top + y_offset))
            
            target_y_rect = pygame.Rect(self.control_left + 155, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), target_y_rect)
            pygame.draw.rect(self.screen, self.colors["border"], target_y_rect, 2)
            target_y_input = self.command_input["inputs"]["target_y"]
            target_y_input_text = self.small_font.render(target_y_input, True, self.colors["text"])
            self.screen.blit(target_y_input_text, (self.control_left + 160, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "target_y" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 160 + self.small_font.size(target_y_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
        elif current_cmd == "REMOVE":
            # 绘制droplet输入
            droplet_text = self.small_font.render("droplet:", True, self.colors["text"])
            self.screen.blit(droplet_text, (self.control_left + 25, self.control_top + y_offset))
            droplet_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), droplet_rect)
            pygame.draw.rect(self.screen, self.colors["border"], droplet_rect, 2)
            droplet_input = self.command_input["inputs"]["droplet"]
            droplet_input_text = self.small_font.render(droplet_input, True, self.colors["text"])
            self.screen.blit(droplet_input_text, (self.control_left + 105, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "droplet" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 105 + self.small_font.size(droplet_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
        elif current_cmd == "SET_CONTAM":
            # 绘制pos输入
            pos_text = self.small_font.render("pos:", True, self.colors["text"])
            self.screen.blit(pos_text, (self.control_left + 25, self.control_top + y_offset))
            pos_x_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), pos_x_rect)
            pygame.draw.rect(self.screen, self.colors["border"], pos_x_rect, 2)
            pos_x_input = self.command_input["inputs"]["pos_contam_x"]
            pos_x_input_text = self.small_font.render(pos_x_input, True, self.colors["text"])
            self.screen.blit(pos_x_input_text, (self.control_left + 85, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "pos_contam_x" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 85 + self.small_font.size(pos_x_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            comma_text = self.small_font.render(",", True, self.colors["text"])
            self.screen.blit(comma_text, (self.control_left + 125, self.control_top + y_offset))
            
            pos_y_rect = pygame.Rect(self.control_left + 135, self.control_top + y_offset - 3, 40, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), pos_y_rect)
            pygame.draw.rect(self.screen, self.colors["border"], pos_y_rect, 2)
            pos_y_input = self.command_input["inputs"]["pos_contam_y"]
            pos_y_input_text = self.small_font.render(pos_y_input, True, self.colors["text"])
            self.screen.blit(pos_y_input_text, (self.control_left + 140, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "pos_contam_y" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 140 + self.small_font.size(pos_y_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
            y_offset += 25
            
            # 绘制level输入
            level_text = self.small_font.render("level:", True, self.colors["text"])
            self.screen.blit(level_text, (self.control_left + 25, self.control_top + y_offset))
            level_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), level_rect)
            pygame.draw.rect(self.screen, self.colors["border"], level_rect, 2)
            level_input = self.command_input["inputs"]["level"]
            level_input_text = self.small_font.render(level_input, True, self.colors["text"])
            self.screen.blit(level_input_text, (self.control_left + 85, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "level" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 85 + self.small_font.size(level_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
            
        elif current_cmd == "WAIT":
            # 绘制ms输入
            ms_text = self.small_font.render("ms:", True, self.colors["text"])
            self.screen.blit(ms_text, (self.control_left + 25, self.control_top + y_offset))
            ms_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 100, 20)
            pygame.draw.rect(self.screen, (255, 255, 255), ms_rect)
            pygame.draw.rect(self.screen, self.colors["border"], ms_rect, 2)
            ms_input = self.command_input["inputs"]["ms"]
            ms_input_text = self.small_font.render(ms_input, True, self.colors["text"])
            self.screen.blit(ms_input_text, (self.control_left + 85, self.control_top + y_offset))
            
            # 绘制光标
            if self.command_input["active_input"] == "ms" and self.command_input["cursor_blink"]:
                cursor_x = self.control_left + 85 + self.small_font.size(ms_input[:self.command_input["cursor_pos"]])[0]
                pygame.draw.line(self.screen, self.colors["text"], 
                               (cursor_x, self.control_top + y_offset + 2), 
                               (cursor_x, self.control_top + y_offset + 18), 2)
        
        elif current_cmd == "ENV":
            # 绘制绝对清洁模式开关
            switch_label = self.small_font.render("Absolutely Clean:", True, self.colors["text"])
            self.screen.blit(switch_label, (self.control_left + 25, self.control_top + y_offset))
            
            switch_rect = pygame.Rect(self.control_left + 160, self.control_top + y_offset - 3, 40, 20)
            # 绘制开关背景
            pygame.draw.rect(self.screen, (200, 200, 200), switch_rect, border_radius=10)
            # 绘制开关按钮
            button_color = (0, 200, 0) if self.absolutely_clean_switch["enabled"] else (150, 150, 150)
            button_x = switch_rect.left + 3 if not self.absolutely_clean_switch["enabled"] else switch_rect.right - 17
            button_rect = pygame.Rect(button_x, switch_rect.top + 3, 14, 14)
            pygame.draw.rect(self.screen, button_color, button_rect, border_radius=7)
            # 保存开关位置用于事件处理
            self.absolutely_clean_switch["rect"] = switch_rect
        
        # 绘制添加按钮
        add_button_rect = pygame.Rect(self.control_left + 20, self.control_top + 330, 80, 30)
        pygame.draw.rect(self.screen, self.colors["button"], add_button_rect)
        pygame.draw.rect(self.screen, self.colors["border"], add_button_rect, 2)
        add_text = self.font.render("Add", True, self.colors["text"])
        add_text_rect = add_text.get_rect(center=add_button_rect.center)
        self.screen.blit(add_text, add_text_rect)
        
        # 绘制已添加的命令
        y_offset = 340  # 调整位置，在命令输入区内部
        if self.command_input["commands"]:
            for i, cmd in enumerate(self.command_input["commands"]):
                if y_offset > 370:  # 限制显示数量，避免与添加按钮重叠
                    break
                cmd_text = self.small_font.render(str(cmd), True, self.colors["text"])
                self.screen.blit(cmd_text, (self.control_left + 25, y_offset))
                y_offset += 15
        
        # 绘制日志区域
        pygame.draw.rect(self.screen, (255, 255, 255), self.log_area["rect"])
        pygame.draw.rect(self.screen, self.colors["border"], self.log_area["rect"], 2)
        # 绘制日志文本
        logs = parser.get_log()[-5:]  # 只显示最后5条日志，为了给每条日志多行显示留出空间
        line_height = 15
        current_y = self.control_top + 385
        
        for log in logs:
            # 为每条日志实现自动换行
            log_lines = []
            current_line = ""
            max_width = 250  # 日志区域宽度减边距
            
            for char in log:
                test_line = current_line + char
                if self.small_font.size(test_line)[0] <= max_width:
                    current_line = test_line
                else:
                    log_lines.append(current_line)
                    current_line = char
            if current_line:
                log_lines.append(current_line)
            
            # 绘制每条日志的所有行
            for line in log_lines:
                log_text = self.small_font.render(line, True, self.colors["text"])
                self.screen.blit(log_text, (self.control_left + 25, current_y))
                current_y += line_height
            current_y += 5  # 日志之间的间距
        
        # 绘制数据看板
        pygame.draw.rect(self.screen, (220, 220, 220), self.data_panel["rect"])
        pygame.draw.rect(self.screen, self.colors["border"], self.data_panel["rect"], 2)
        # 绘制数据
        data_texts = [
            f"Time: {current_time/1000:.1f} s",
            f"Droplets: {len(parser.get_droplets())}",
            f"Speed: {simulation_speed:.1f}x"
        ]
        for i, text in enumerate(data_texts):
            data_text = self.small_font.render(text, True, self.colors["text"])
            self.screen.blit(data_text, (self.control_left + 25, self.control_top + 555 + i * 20))
    
    def handle_event(self, event, grid, parser):
        """处理事件"""
        if event.type == pygame.QUIT:
            return False
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # 检查网格点击
            if (self.grid_left <= event.pos[0] <= self.grid_left + self.grid_width and
                self.grid_top <= event.pos[1] <= self.grid_top + self.grid_height):
                # 计算网格坐标
                x = (event.pos[0] - self.grid_left) // config.CELL_SIZE
                y = (event.pos[1] - self.grid_top) // config.CELL_SIZE
                if 0 <= x < config.GRID_COLS and 0 <= y < config.GRID_ROWS:
                    # 切换网格状态
                    grid.toggle_status(x, y)
            
            # 检查按钮点击
            for name, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    if name == "play":
                        return "play"
                    elif name == "pause":
                        return "pause"
                    elif name == "step":
                        return "step"
                    elif name == "reset":
                        return "reset"
                    elif name == "load":
                        return "load"
            
            # 检查速度滑块点击
            if self.speed_slider["rect"].collidepoint(event.pos):
                # 更新滑块位置
                self.speed_slider["handle"].x = event.pos[0]
                # 计算速度值（1x~5x）
                ratio = (self.speed_slider["handle"].x - self.speed_slider["rect"].left) / self.speed_slider["rect"].width
                self.speed_slider["value"] = 1.0 + ratio * 4.0
                return "speed"
            
            # 检查绝对清洁模式开关点击（仅在ENV模式下）
            if self.command_input["current_cmd"] == "ENV" and self.absolutely_clean_switch["rect"].collidepoint(event.pos):
                # 切换开关状态
                self.absolutely_clean_switch["enabled"] = not self.absolutely_clean_switch["enabled"]
                # 更新网格的绝对清洁模式
                grid.absolutely_clean = self.absolutely_clean_switch["enabled"]
                return "absolutely_clean"
            
            # 检查命令类型选择框点击
            cmd_rect = pygame.Rect(self.control_left + 100, self.control_top + 165 - 5, 180, 25)
            if cmd_rect.collidepoint(event.pos):
                # 切换下拉菜单状态
                self.command_input["dropdown_open"] = not self.command_input["dropdown_open"]
                return "command_type"
            
            # 检查下拉菜单项点击
            if self.command_input["dropdown_open"]:
                y_offset = 165 + 20
                for i, cmd_type in enumerate(self.cmd_types):
                    item_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset + i * 25, 180, 25)
                    if item_rect.collidepoint(event.pos):
                        self.command_input["current_cmd"] = cmd_type
                        self.command_input["dropdown_open"] = False
                        return "command_type"
            
            # 检查参数输入框点击
            current_cmd = self.command_input["current_cmd"]
            y_offset = 165 + 30
            
            if current_cmd == "CREATE":
                # 检查id输入框
                id_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 100, 20)
                if id_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "id"
                else:
                    # 检查pos_x输入框
                    pos_x_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset + 25 - 3, 40, 20)
                    if pos_x_rect.collidepoint(event.pos):
                        self.command_input["active_input"] = "pos_x"
                    else:
                        # 检查pos_y输入框
                        pos_y_rect = pygame.Rect(self.control_left + 135, self.control_top + y_offset + 25 - 3, 40, 20)
                        if pos_y_rect.collidepoint(event.pos):
                            self.command_input["active_input"] = "pos_y"
                        else:
                            self.command_input["active_input"] = None
            
            elif current_cmd == "MOVE":
                # 检查droplet输入框
                droplet_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
                if droplet_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "droplet"
                else:
                    # 检查target_x输入框
                    target_x_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset + 25 - 3, 40, 20)
                    if target_x_rect.collidepoint(event.pos):
                        self.command_input["active_input"] = "target_x"
                    else:
                        # 检查target_y输入框
                        target_y_rect = pygame.Rect(self.control_left + 155, self.control_top + y_offset + 25 - 3, 40, 20)
                        if target_y_rect.collidepoint(event.pos):
                            self.command_input["active_input"] = "target_y"
                        else:
                            self.command_input["active_input"] = None
            
            elif current_cmd == "MERGE":
                # 检查droplet1输入框
                droplet1_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
                if droplet1_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "droplet1"
                else:
                    # 检查droplet2输入框
                    droplet2_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset + 25 - 3, 100, 20)
                    if droplet2_rect.collidepoint(event.pos):
                        self.command_input["active_input"] = "droplet2"
                    else:
                        # 检查new_id输入框
                        new_id_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset + 50 - 3, 100, 20)
                        if new_id_rect.collidepoint(event.pos):
                            self.command_input["active_input"] = "new_id"
                        else:
                            # 检查target_x输入框
                            target_x_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset + 75 - 3, 40, 20)
                            if target_x_rect.collidepoint(event.pos):
                                self.command_input["active_input"] = "target_x"
                            else:
                                # 检查target_y输入框
                                target_y_rect = pygame.Rect(self.control_left + 155, self.control_top + y_offset + 75 - 3, 40, 20)
                                if target_y_rect.collidepoint(event.pos):
                                    self.command_input["active_input"] = "target_y"
                                else:
                                    self.command_input["active_input"] = None
            
            elif current_cmd == "REMOVE":
                # 检查droplet输入框
                droplet_rect = pygame.Rect(self.control_left + 100, self.control_top + y_offset - 3, 100, 20)
                if droplet_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "droplet"
                else:
                    self.command_input["active_input"] = None
            
            elif current_cmd == "SET_CONTAM":
                # 检查pos_x输入框
                pos_x_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 40, 20)
                if pos_x_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "pos_contam_x"
                else:
                    # 检查pos_y输入框
                    pos_y_rect = pygame.Rect(self.control_left + 135, self.control_top + y_offset - 3, 40, 20)
                    if pos_y_rect.collidepoint(event.pos):
                        self.command_input["active_input"] = "pos_contam_y"
                    else:
                        # 检查level输入框
                        level_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset + 25 - 3, 100, 20)
                        if level_rect.collidepoint(event.pos):
                            self.command_input["active_input"] = "level"
                        else:
                            self.command_input["active_input"] = None
            
            elif current_cmd == "WAIT":
                # 检查ms输入框
                ms_rect = pygame.Rect(self.control_left + 80, self.control_top + y_offset - 3, 100, 20)
                if ms_rect.collidepoint(event.pos):
                    self.command_input["active_input"] = "ms"
                else:
                    self.command_input["active_input"] = None
            
            # 检查添加按钮点击
            add_button_rect = pygame.Rect(self.control_left + 20, self.control_top + 330, 80, 30)
            if add_button_rect.collidepoint(event.pos):
                return "add_command"
        
        elif event.type == pygame.MOUSEMOTION:
            # 处理滑块拖动
            if pygame.mouse.get_pressed()[0] and self.speed_slider["handle"].collidepoint(event.pos):
                # 更新滑块位置
                self.speed_slider["handle"].x = max(self.speed_slider["rect"].left, 
                                                   min(event.pos[0], self.speed_slider["rect"].right))
                # 计算速度值（1x~5x）
                ratio = (self.speed_slider["handle"].x - self.speed_slider["rect"].left) / self.speed_slider["rect"].width
                self.speed_slider["value"] = 1.0 + ratio * 4.0
                return "speed"
        
        elif event.type == pygame.KEYDOWN:
            # 处理命令参数输入
            if self.command_input["active_input"] and self.command_input["active_input"] in self.command_input["inputs"]:
                input_field = self.command_input["active_input"]
                if event.key == pygame.K_BACKSPACE:
                    if self.command_input["cursor_pos"] > 0:
                        # 删除光标前的字符
                        text = self.command_input["inputs"][input_field]
                        cursor_pos = self.command_input["cursor_pos"]
                        self.command_input["inputs"][input_field] = text[:cursor_pos-1] + text[cursor_pos:]
                        self.command_input["cursor_pos"] = max(0, cursor_pos - 1)
                elif event.key == pygame.K_LEFT:
                    # 光标左移
                    self.command_input["cursor_pos"] = max(0, self.command_input["cursor_pos"] - 1)
                elif event.key == pygame.K_RIGHT:
                    # 光标右移
                    text = self.command_input["inputs"][input_field]
                    cursor_pos = self.command_input["cursor_pos"]
                    self.command_input["cursor_pos"] = min(len(text), cursor_pos + 1)
                else:
                    # 只允许数字输入的字段
                    if input_field in ["pos_x", "pos_y", "target_x", "target_y", "pos_contam_x", "pos_contam_y", "level", "ms"]:
                        if event.unicode.isdigit():
                            # 在光标位置插入字符
                            text = self.command_input["inputs"][input_field]
                            cursor_pos = self.command_input["cursor_pos"]
                            self.command_input["inputs"][input_field] = text[:cursor_pos] + event.unicode + text[cursor_pos:]
                            self.command_input["cursor_pos"] = cursor_pos + 1
                    else:
                        # 允许字母和数字输入
                        # 在光标位置插入字符
                        text = self.command_input["inputs"][input_field]
                        cursor_pos = self.command_input["cursor_pos"]
                        self.command_input["inputs"][input_field] = text[:cursor_pos] + event.unicode + text[cursor_pos:]
                        self.command_input["cursor_pos"] = cursor_pos + 1
        
        elif event.type == pygame.DROPFILE:
            # 处理文件拖拽
            file_path = event.file
            if file_path.endswith(".json"):
                parser.load_file(file_path)
                return "load"
        
        return True
    
    def get_speed(self):
        """获取当前速度"""
        return self.speed_slider["value"]
    
    def get_commands(self):
        """获取命令列表"""
        return self.command_input["commands"]
    
    def clear_commands(self):
        """清空命令列表"""
        self.command_input["commands"] = []
    
    def add_command(self, cmd):
        """添加命令"""
        self.command_input["commands"].append(cmd)
    
    def get_current_command(self):
        """获取当前命令类型"""
        return self.command_input["current_cmd"]
    
    def get_inputs(self):
        """获取当前输入参数"""
        return self.command_input["inputs"]
    
    def clear_inputs(self):
        """清空输入参数"""
        for key in self.command_input["inputs"]:
            self.command_input["inputs"][key] = ""
    
    def set_logs(self, logs):
        """设置日志"""
        self.log_area["logs"] = logs
    
    def quit(self):
        """退出Pygame"""
        pygame.quit()