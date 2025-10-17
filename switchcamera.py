import cv2
import sys
import time
import threading
from contextlib import redirect_stderr

class CameraManager:
    """Optimized camera management with pre-loading and caching"""
    
    def __init__(self):
        self.cameras = {}
        self.available_indices = []
        self.current_index = None
        
    def suppress_cv2_errors(self):
        """Context manager to suppress OpenCV errors"""
        class DevNull:
            def write(self, msg):
                if 'obsensor_uvc_stream_channel.cpp' not in msg and 'Camera index out of range' not in msg:
                    sys.__stderr__.write(msg)
            def flush(self):
                pass
        return redirect_stderr(DevNull())
    
    def scan_cameras(self, max_cams=10):
        """Fast camera scanning with optimized settings"""
        print("🔍 Scanning for cameras...")
        self.available_indices = []
        
        # Set OpenCV log level to suppress warnings
        try:
            cv2.setLogLevel(0)
        except AttributeError:
            pass
        
        with self.suppress_cv2_errors():
            for i in range(max_cams):
                # Use DirectShow for faster camera access on Windows
                cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
                
                if cap.isOpened():
                    # Quick settings for fast detection
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)  # Lower res for detection
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
                    
                    # Quick test
                    ret = cap.grab()
                    if ret:
                        self.available_indices.append(i)
                        print(f"✅ Camera {i} detected")
                    
                    cap.release()
                
                # Small delay to prevent system overload
                time.sleep(0.03)
        
        print(f"Found {len(self.available_indices)} cameras: {self.available_indices}")
        return self.available_indices
    
    def open_camera_optimized(self, index):
        """Open camera with optimized settings for performance"""
        with self.suppress_cv2_errors():
            # Use DirectShow backend for better performance
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
            
            if cap.isOpened():
                # Performance optimizations
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)      # Minimal latency
                cap.set(cv2.CAP_PROP_FPS, 30)            # Target FPS
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Reasonable resolution
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                
                # Auto settings for better performance
                cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)   # Auto exposure
                cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)       # Auto focus
                
                # Test camera
                ret = cap.grab()
                if ret:
                    return cap
            
            cap.release()
        return None
    
    def preload_cameras(self):
        """Pre-load all available cameras for instant switching"""
        print("🚀 Pre-loading cameras for fast switching...")
        for index in self.available_indices:
            if index not in self.cameras:
                cap = self.open_camera_optimized(index)
                if cap:
                    self.cameras[index] = cap
                    print(f"📷 Camera {index} pre-loaded")
    
    def get_camera(self, index):
        """Get camera object, creating if needed"""
        if index in self.cameras and self.cameras[index] is not None:
            return self.cameras[index]
        
        cap = self.open_camera_optimized(index)
        if cap:
            self.cameras[index] = cap
        return cap
    
    def switch_to_next(self):
        """Switch to next available camera"""
        if len(self.available_indices) < 2:
            return self.current_index
        
        current_pos = self.available_indices.index(self.current_index)
        next_index = self.available_indices[(current_pos + 1) % len(self.available_indices)]
        
        return next_index
    
    def cleanup(self):
        """Clean up all camera resources"""
        for cap in self.cameras.values():
            if cap:
                cap.release()
        self.cameras.clear()

def run_optimized_camera_app():
    """Main application with optimized performance"""
    
    # Initialize camera manager
    cam_manager = CameraManager()
    
    # Quick camera scan
    start_time = time.time()
    available_cameras = cam_manager.scan_cameras()
    scan_time = time.time() - start_time
    print(f"⚡ Camera scan completed in {scan_time:.2f} seconds")
    
    if not available_cameras:
        print("❌ No cameras found!")
        return
    
    # Pre-load cameras for fast switching
    cam_manager.preload_cameras()
    
    # Set initial camera
    cam_manager.current_index = available_cameras[0]
    current_cap = cam_manager.get_camera(cam_manager.current_index)
    
    if not current_cap:
        print(f"❌ Failed to initialize camera {cam_manager.current_index}")
        return
    
    print("\n🎥 Optimized Photo Booth Started!")
    print("Controls:")
    print("  's' - Switch camera (instant switching)")
    print("  'c' - Capture photo")
    print("  'r' - Rescan cameras") 
    print("  'q' - Quit")
    
    photo_count = 0
    frame_skip = 0
    SKIP_FRAMES = 1  # Process every other frame for better performance
    
    try:
        while True:
            # Frame skipping for performance
            frame_skip += 1
            if frame_skip % SKIP_FRAMES != 0:
                current_cap.grab()
                cv2.waitKey(1)
                continue
            
            ret, frame = current_cap.read()
            if not ret:
                print(f"⚠️ Lost connection to camera {cam_manager.current_index}")
                # Try to reconnect
                current_cap = cam_manager.get_camera(cam_manager.current_index)
                if not current_cap:
                    print("❌ Cannot reconnect to camera")
                    break
                continue
            
            # Efficient overlay rendering
            cv2.putText(frame, f"Camera {cam_manager.current_index} | {frame.shape[1]}x{frame.shape[0]}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.putText(frame, "s:switch c:capture r:rescan q:quit", 
                       (10, frame.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            
            cv2.imshow("Optimized Photo Booth", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Switch camera (instant)
            if key == ord('s') and len(available_cameras) > 1:
                start_switch = time.time()
                next_index = cam_manager.switch_to_next()
                
                next_cap = cam_manager.get_camera(next_index)
                if next_cap:
                    cam_manager.current_index = next_index
                    current_cap = next_cap
                    switch_time = time.time() - start_switch
                    print(f"⚡ Switched to camera {next_index} in {switch_time:.3f}s")
                else:
                    print(f"❌ Camera {next_index} not available")
            
            # Capture photo
            elif key == ord('c'):
                photo_count += 1
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"photo_cam{cam_manager.current_index}_{timestamp}_{photo_count:03d}.jpg"
                cv2.imwrite(filename, frame)
                print(f"📸 Photo saved: {filename}")
                
                # Quick flash effect
                flash = frame.copy()
                flash.fill(255)
                cv2.imshow("Optimized Photo Booth", flash)
                cv2.waitKey(30)
            
            # Rescan cameras
            elif key == ord('r'):
                print("🔄 Rescanning cameras...")
                cam_manager.cleanup()
                available_cameras = cam_manager.scan_cameras()
                if available_cameras:
                    cam_manager.preload_cameras()
                    if cam_manager.current_index not in available_cameras:
                        cam_manager.current_index = available_cameras[0]
                    current_cap = cam_manager.get_camera(cam_manager.current_index)
                    print("✅ Rescan complete")
                else:
                    print("❌ No cameras found after rescan")
                    break
            
            # Quit
            elif key == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    
    finally:
        # Cleanup
        cam_manager.cleanup()
        cv2.destroyAllWindows()
        print("✅ Photo Booth closed cleanly")

if __name__ == "__main__":
    run_optimized_camera_app()