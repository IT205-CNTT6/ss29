from abc import ABC, abstractmethod

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code, device_name):
        self.device_code = device_code
        self._device_name = device_name.strip().upper()
        self.__operating_hours = 0.0

    @property
    def device_name(self):
        return self._device_name

    @property
    def operating_hours(self):
        return self.__operating_hours

    def add_hours(self, hours):
        if hours > 0:
            self.__operating_hours += hours

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    def __add__(self, other):
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        return self.operating_hours < other.operating_hours


class ProductionRobot(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self):
        return f"Hiệu suất OEE: Đã làm {self.completed_products} sản phẩm."

    def run_diagnostic(self):
        if self.completed_products > 10000:
            return "CẢNH BÁO: Cần bảo dưỡng do vượt quá 10,000 sản phẩm!"
        return "Robot hoạt động bình thường."


class ThermalSensor(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0

    def track_performance(self):
        return f"Nhiệt độ hiện tại: {self.current_temperature}°C"

    def run_diagnostic(self):
        if self.current_temperature > 80.0:
            return "NGUY HIỂM: Vượt ngưỡng nhiệt độ an toàn!"
        return "Nhiệt độ ổn định."


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self):
        return f"{ProductionRobot.track_performance(self)} | {ThermalSensor.track_performance(self)}"

    def run_diagnostic(self):
        return f"Robot: {ProductionRobot.run_diagnostic(self)} - Sensor: {ThermalSensor.run_diagnostic(self)}"


class MQTTEngineGateway:
    def process_stream(self, device):
        print(f"[MQTT] Đã xuất dữ liệu thiết bị {device.device_code} lên Cloud.")


def export_data(gateway, device):
    if hasattr(gateway, "process_stream"):
        gateway.process_stream(device)
    else:
        print("[Lỗi] Cổng ngoại vi không tương thích!")


def main():
    devices_list = []
    current_device = None

    while True:
        print("\n--- MENU ---")
        print("1. Thêm thiết bị")
        print("2. Xem thông tin & MRO")
        print("3. Cập nhật số liệu & Xem hiệu suất")
        print("4. Chẩn đoán lỗi")
        print("5. So sánh & Cộng giờ (Toán tử)")
        print("6. Xuất dữ liệu (Duck Typing)")
        print("7. Thoát")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice in ["2", "3", "4", "5", "6"] and current_device is None:
            print("[Lỗi ERR-IOT-02] Chưa có thiết bị nào! Hãy thêm thiết bị trước.")
            continue

        match choice:
            case "1":
                print("1. Robot | 2. Cảm biến | 3. Thiết bị Lai")
                loai = input("Chọn loại: ")
                code = input("Nhập mã (10 ký tự): ")
                name = input("Nhập tên: ")
                
                if len(code) != 10:
                    print("[Lỗi ERR-IOT-01] Mã phải đúng 10 ký tự!")
                    continue

                if loai == "1": current_device = ProductionRobot(code, name)
                elif loai == "2": current_device = ThermalSensor(code, name)
                else: current_device = HybridSmartActuator(code, name)
                
                devices_list.append(current_device)
                print(f"Đã thêm: {current_device.device_name}")

            case "2":
                print(f"Mã: {current_device.device_code} | Tên: {current_device.device_name}")
                print(f"Giờ chạy: {current_device.operating_hours} giờ")
                mro_names = [c.__name__ for c in current_device.__class__.__mro__]
                print(f"MRO: {' -> '.join(mro_names)}")

            case "3":
                try:
                    hrs = float(input("Nhập số giờ chạy mới: "))
                    current_device.add_hours(hrs)
                    
                    if isinstance(current_device, ProductionRobot):
                        current_device.completed_products += int(input("Nhập số sản phẩm: "))
                    if isinstance(current_device, ThermalSensor):
                        current_device.current_temperature = float(input("Nhập nhiệt độ: "))
                        
                    print(current_device.track_performance())
                except ValueError:
                    print("[Lỗi ERR-IOT-03] Vui lòng nhập đúng số!")

            case "4":
                print(f"Kết quả chẩn đoán: {current_device.run_diagnostic()}")
                print(f"Chi phí bảo trì gốc: {current_device.base_maintenance_cost} VND")

            case "5":
                if len(devices_list) < 2:
                    print("Cần ít nhất 2 thiết bị trong hệ thống để so sánh.")
                    continue
                devA = devices_list[0]
                devB = devices_list[1]
                print(f"Thiết bị A ({devA.device_code}): {devA.operating_hours}h")
                print(f"Thiết bị B ({devB.device_code}): {devB.operating_hours}h")
                print(f"A ít giờ hơn B? -> {devA < devB}")
                print(f"Tổng giờ chạy của cả hai: {devA + devB} giờ")

            case "6":
                gateway = MQTTEngineGateway()
                export_data(gateway, current_device)

            case "7":
                print("Tạm biệt!")
                break

            case _:
                print("[Lỗi ERR-IOT-06] Lựa chọn từ 1 đến 7 thôi bạn nhé!")


if __name__ == "__main__":
    main()