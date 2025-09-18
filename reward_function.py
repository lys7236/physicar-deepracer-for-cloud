# import math

# # =================================================================================
# # 1. 상태 저장을 위한 클래스 (변경 없음)
# # =================================================================================
# # 딥레이서 환경에 따라 클래스나 전역 변수 사용이 제한될 수 있습니다.
# class State:
#     def __init__(self):
#         self.prev_steering_angle = 0.0

#     def reset(self):
#         self.prev_steering_angle = 0.0

# # 클래스 인스턴스 생성
# state = State()

# # =================================================================================
# # 2. 튜닝을 위한 하이퍼파라미터 (S자 코스 공략 최종안)
# # =================================================================================
# # 보상 가중치
# W_PROGRESS = 2.0
# W_SPEED_OPTIMAL = 3.0
# W_HEADING_OPTIMAL = 2.5
# W_STEERING_SMOOTH = 0.5      # <<-- 값 낮춤 (민첩한 방향 전환 허용)
# W_CENTER_LANE = 0.5

# # 경로 예측 파라미터
# CURVATURE_LOOKAHEAD_WPS = 5
# HEADING_LOOKAHEAD_WPS = 5        # <<-- 값 낮춤 (가까운 코너에 집중)

# # 속도 제어 파라미터 (★★★★★ 사용자의 액션 스페이스에 맞게 수정 필수 ★★★★★)
# # 예: 액션 스페이스 속도가 [1.5, 2.5, 4.0] 이라면 아래와 같이 설정
# MIN_SPEED = 1.5  # 액션 스페이스의 '최소 속도'로 설정하세요.
# MAX_SPEED = 3.6  # 액션 스페이스의 '최대 속도'로 설정하세요.
# SPEED_THRESHOLD = 0.5

# # =================================================================================
# # 3. 메인 보상 함수
# # =================================================================================
# def reward_function(params):
#     """
#     S자 코스 공략에 최적화된 고급 보상 함수
#     """
#     # ==================================================
#     # 파라미터 추출
#     # ==================================================
#     x, y = params['x'], params['y']
#     waypoints = params['waypoints']
#     closest_waypoints = params['closest_waypoints']
#     heading = params['heading']
#     speed = params['speed']
#     steering_angle = params['steering_angle']
#     track_width = params['track_width']
#     distance_from_center = params['distance_from_center']
#     all_wheels_on_track = params['all_wheels_on_track']
#     progress = params['progress']
#     steps = params['steps']

#     # ==================================================
#     # 에피소드 시작 시 상태 초기화
#     # ==================================================
#     if steps < 3:
#         state.reset()

#     # ==================================================
#     # 즉시 실패 조건
#     # ==================================================
#     if not all_wheels_on_track or params['is_crashed'] or progress == 0:
#         return 1e-3

#     # ==================================================
#     # "미래" 예측: 최적 경로 및 속도 계산
#     # ==================================================
#     next_wp_index = closest_waypoints[1]
#     num_waypoints = len(waypoints)

#     # 1. 트랙 곡률(Curvature) 계산
#     p1_idx = next_wp_index
#     p2_idx = (p1_idx + CURVATURE_LOOKAHEAD_WPS) % num_waypoints
#     p3_idx = (p2_idx + CURVATURE_LOOKAHEAD_WPS) % num_waypoints
    
#     p1 = waypoints[p1_idx]
#     p2 = waypoints[p2_idx]
#     p3 = waypoints[p3_idx]

#     angle1 = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
#     angle2 = math.degrees(math.atan2(p3[1] - p2[1], p3[0] - p2[0]))
    
#     curvature = abs(angle2 - angle1)
#     if curvature > 180:
#         curvature = 360 - curvature
    
#     # 2. 곡률 기반 최적 속도(Target Speed) 계산
#     # <<-- 15.0에서 대폭 상향하여 코너 감속 기준 완화
#     CURVATURE_SENSITIVITY = 28.0
#     normalized_curvature = min(curvature / CURVATURE_SENSITIVITY, 1.0)
#     target_speed = MAX_SPEED - normalized_curvature * (MAX_SPEED - MIN_SPEED)

#     # 3. 최적 헤딩(Target Heading) 계산
#     target_wp_idx = (next_wp_index + HEADING_LOOKAHEAD_WPS) % num_waypoints
#     target_point = waypoints[target_wp_idx]
#     target_heading = math.degrees(math.atan2(target_point[1] - y, target_point[0] - x))
    
#     heading_diff = abs(target_heading - heading)
#     if heading_diff > 180:
#         heading_diff = 360 - heading_diff

#     # ==================================================
#     # 개별 보상 계산
#     # ==================================================
#     progress_reward = progress / 100.0

#     speed_diff = abs(speed - target_speed)
#     if speed_diff < SPEED_THRESHOLD:
#         speed_reward = 1.0
#     else:
#         speed_reward = math.exp(-0.5 * speed_diff)

#     heading_reward = math.cos(math.radians(heading_diff))

#     steering_diff = abs(steering_angle - state.prev_steering_angle)
#     smoothness_reward = max(1.0 - (steering_diff / 15.0), 0.0)

#     marker_1 = 0.1 * track_width
#     marker_2 = 0.5 * track_width
#     if distance_from_center <= marker_1:
#         center_lane_reward = 1.0
#     elif distance_from_center <= marker_2:
#         center_lane_reward = 0.5
#     else:
#         center_lane_reward = 1e-3

#     # ==================================================
#     # 최종 보상 계산 (가중치 적용)
#     # ==================================================
#     total_reward = (W_PROGRESS * progress_reward) + \
#                    (W_SPEED_OPTIMAL * speed_reward) + \
#                    (W_HEADING_OPTIMAL * heading_reward) + \
#                    (W_STEERING_SMOOTH * smoothness_reward) + \
#                    (W_CENTER_LANE * center_lane_reward)
    
#     # ==================================================
#     # 상태 업데이트 및 값 반환
#     # ==================================================
#     state.prev_steering_angle = steering_angle

#     return float(max(total_reward, 1e-3))
import math

# =================================================================================
# 1. 상태 저장을 위한 클래스 (변경 없음)
# =================================================================================
class State:
    def __init__(self):
        self.prev_steering_angle = 0.0

    def reset(self):
        self.prev_steering_angle = 0.0

# 클래스 인스턴스 생성
state = State()

# =================================================================================
# 2. 튜닝을 위한 하이퍼파라미터 (랩타임 단축 최종안)
# =================================================================================
# 보상 가중치
W_PROGRESS = 2.0
W_SPEED_OPTIMAL = 3.0
W_HEADING_OPTIMAL = 2.5
W_STEERING_SMOOTH = 0.5
W_CENTER_LANE = 0.0           # <<-- 변경: 중앙선 제약 제거로 자유로운 라인 공략 허용

# 경로 예측 파라미터
CURVATURE_LOOKAHEAD_WPS = 5
HEADING_LOOKAHEAD_WPS = 8     # <<-- 변경: 더 멀리 보고 부드러운 경로 계획

# 속도 제어 파라미터 (★★★★★ 사용자의 액션 스페이스에 맞게 수정 필수 ★★★★★)
# 예: 액션 스페이스 속도가 [1.5, ..., 4.0] 이라면 아래와 같이 설정
MIN_SPEED = 1.5               # 액션 스페이스의 '최소 속도'로 설정하세요.
MAX_SPEED = 4.0               # <<-- 변경: 액션 스페이스의 '최대 속도'로 설정하세요.
SPEED_THRESHOLD = 0.5

# =================================================================================
# 3. 메인 보상 함수
# =================================================================================
def reward_function(params):
    """
    S자 코스 공략 및 랩타임 단축에 최적화된 고급 보상 함수 (공격적 튜닝)
    """
    # ==================================================
    # 파라미터 추출
    # ==================================================
    x, y = params['x'], params['y']
    waypoints = params['waypoints']
    closest_waypoints = params['closest_waypoints']
    heading = params['heading']
    speed = params['speed']
    steering_angle = params['steering_angle']
    track_width = params['track_width']
    distance_from_center = params['distance_from_center']
    all_wheels_on_track = params['all_wheels_on_track']
    progress = params['progress']
    steps = params['steps']

    # ==================================================
    # 에피소드 시작 시 상태 초기화
    # ==================================================
    if steps < 3:
        state.reset()

    # ==================================================
    # 즉시 실패 조건
    # ==================================================
    if not all_wheels_on_track or params['is_crashed'] or progress == 0:
        return 1e-3

    # ==================================================
    # "미래" 예측: 최적 경로 및 속도 계산
    # ==================================================
    next_wp_index = closest_waypoints[1]
    num_waypoints = len(waypoints)

    # 1. 트랙 곡률(Curvature) 계산
    p1_idx = next_wp_index
    p2_idx = (p1_idx + CURVATURE_LOOKAHEAD_WPS) % num_waypoints
    p3_idx = (p2_idx + CURVATURE_LOOKAHEAD_WPS) % num_waypoints
    
    p1 = waypoints[p1_idx]
    p2 = waypoints[p2_idx]
    p3 = waypoints[p3_idx]

    angle1 = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
    angle2 = math.degrees(math.atan2(p3[1] - p2[1], p3[0] - p2[0]))
    
    curvature = abs(angle2 - angle1)
    if curvature > 180:
        curvature = 360 - curvature
    
    # 2. 곡률 기반 최적 속도(Target Speed) 계산
    CURVATURE_SENSITIVITY = 35.0 # <<-- 변경: 코너 감속 기준을 대폭 완화
    normalized_curvature = min(curvature / CURVATURE_SENSITIVITY, 1.0)
    target_speed = MAX_SPEED - normalized_curvature * (MAX_SPEED - MIN_SPEED)

    # 3. 최적 헤딩(Target Heading) 계산
    target_wp_idx = (next_wp_index + HEADING_LOOKAHEAD_WPS) % num_waypoints
    target_point = waypoints[target_wp_idx]
    target_heading = math.degrees(math.atan2(target_point[1] - y, target_point[0] - x))
    
    heading_diff = abs(target_heading - heading)
    if heading_diff > 180:
        heading_diff = 360 - heading_diff

    # ==================================================
    # 개별 보상 계산
    # ==================================================
    progress_reward = progress / 100.0

    speed_diff = abs(speed - target_speed)
    if speed_diff < SPEED_THRESHOLD:
        speed_reward = 1.0
    else:
        speed_reward = math.exp(-0.5 * speed_diff)

    heading_reward = math.cos(math.radians(heading_diff))

    steering_diff = abs(steering_angle - state.prev_steering_angle)
    smoothness_reward = max(1.0 - (steering_diff / 15.0), 0.0)

    # 중앙선 보상은 가중치가 0이므로 계산은 되지만 최종 보상에 영향을 주지 않음
    marker_1 = 0.1 * track_width
    marker_2 = 0.5 * track_width
    if distance_from_center <= marker_1:
        center_lane_reward = 1.0
    elif distance_from_center <= marker_2:
        center_lane_reward = 0.5
    else:
        center_lane_reward = 1e-3

    # ==================================================
    # 최종 보상 계산 (가중치 적용)
    # ==================================================
    total_reward = (W_PROGRESS * progress_reward) + \
                     (W_SPEED_OPTIMAL * speed_reward) + \
                     (W_HEADING_OPTIMAL * heading_reward) + \
                     (W_STEERING_SMOOTH * smoothness_reward) + \
                     (W_CENTER_LANE * center_lane_reward) # 이 항은 0이 됨
    
    # ==================================================
    # 상태 업데이트 및 값 반환
    # ==================================================
    state.prev_steering_angle = steering_angle

    return float(max(total_reward, 1e-3))