import cv2
import sys
import os

def list_cameras(max_cams=10):
    """
    Optimized camera detection with faster scanning
    """
    available = []
    
    # Try to suppress OpenCV logging if available
    try:
        cv2.setLogLevel(0)  # 0 = Silent, 1 = Fatal, 2 = Error, 3 = Warning, 4 = Info, 5 = Debug
    except AttributeError:
        pass  # Older OpenCV versions might not have this
    
    print("Scanning for available cameras...")
    
    for i in range(max_cams):
        # Use CAP_DSHOW on Windows for faster detection
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        
        if cap.isOpened():
            # Set buffer size for faster operation
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Quick test - just grab a frame instead of full read
            ret = cap.grab()
            if ret:
                available.append(i)
                print(f"✓ Camera {i} detected and working")
            else:
                print(f"✗ Camera {i} detected but not working")
            cap.release()
        
        # Small delay to prevent system overload
        import time
        time.sleep(0.05)
    
    return available

def get_camera_info(camera_index):
    """Get detailed information about a specific camera with optimized access"""
    # Use CAP_DSHOW for better performance on Windows
    cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
    
    if cap.isOpened():
        # Set optimized settings
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Quick test - grab instead of full read for speed
        ret = cap.grab()
        if ret:
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            # Get additional camera properties (these might be slow on some cameras)
            try:
                brightness = cap.get(cv2.CAP_PROP_BRIGHTNESS)
                contrast = cap.get(cv2.CAP_PROP_CONTRAST)
                saturation = cap.get(cv2.CAP_PROP_SATURATION)
            except:
                brightness = contrast = saturation = -1
            
            cap.release()
            return {
                'index': camera_index,
                'width': width,
                'height': height,
                'fps': fps,
                'brightness': brightness,
                'contrast': contrast,
                'saturation': saturation
            }
        cap.release()
    return None

def test_camera_live(camera_index):
    """Test camera with live preview (press 'q' to quit)"""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"Cannot open camera {camera_index}")
        return False
    
    print(f"Testing camera {camera_index} - Press 'q' to quit, 's' to save a test image")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Can't receive frame")
            break
        
        cv2.imshow(f'Camera {camera_index} Test', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f'camera_{camera_index}_test.jpg'
            cv2.imwrite(filename, frame)
            print(f"Test image saved as {filename}")
    
    cap.release()
    cv2.destroyAllWindows()
    return True

# Main execution
if __name__ == "__main__":
    # List available cameras
    available_cameras = list_cameras()
    
    if not available_cameras:
        print("\n❌ No working cameras found!")
        print("Make sure your camera is properly connected and not being used by another application.")
    else:
        print(f"\n✅ Found {len(available_cameras)} working camera(s): {available_cameras}")
        
        # Get detailed info for each camera
        print("\n📋 Camera Details:")
        print("-" * 50)
        for cam_idx in available_cameras:
            info = get_camera_info(cam_idx)
            if info:
                print(f"Camera {cam_idx}:")
                print(f"  Resolution: {info['width']}x{info['height']}")
                print(f"  FPS: {info['fps']:.1f}")
                print(f"  Brightness: {info['brightness']:.1f}")
                print(f"  Contrast: {info['contrast']:.1f}")
                print(f"  Saturation: {info['saturation']:.1f}")
                print()
        
        # Ask if user wants to test camera
        if len(available_cameras) == 1:
            test_choice = input(f"Would you like to test camera {available_cameras[0]} live? (y/n): ").lower()
            if test_choice == 'y':
                test_camera_live(available_cameras[0])
        else:
            print("Multiple cameras found. You can test them individually by calling:")
            for cam_idx in available_cameras:
                print(f"  test_camera_live({cam_idx})")
