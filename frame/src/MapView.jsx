import React, { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// 怪物类型图标颜色
const MONSTER_COLORS = {
  '牛': '#92400e',
  '女': '#ef4444', 
  '鱼': '#3b82f6',
  '刀': '#a78bfa'
}

export default function MapView({ markers = [], waypoints = [], monsterMarkers = [], onAdd, onDelete, flyTo }) {
  const mapRef = useRef(null)
  const mapInstance = useRef(null)
  const markersLayer = useRef(null)
  const waypointsLayer = useRef(null)
  const monsterLayer = useRef(null)

  // 初始化地图
  useEffect(() => {
    if (mapInstance.current) return

    // 创建地图实例
    const map = L.map(mapRef.current, {
      crs: L.CRS.Simple,
      minZoom: -2,
      maxZoom: 2,
      zoomControl: true,
      attributionControl: false
    })

    // 地图边界 (7200x6834 图像 - AI增强的 map Point)
    const bounds = [[0, 0], [6834, 7200]]
    
    // 添加地图底图 (使用AI增强的高清底图)
    L.imageOverlay('/assets/map-base-hq.webp', bounds).addTo(map)
    
    // 设置初始视图 (显示地图中心区域)
    map.setView([3417, 3600], 0)

    // 创建图层组
    markersLayer.current = L.layerGroup().addTo(map)
    waypointsLayer.current = L.layerGroup().addTo(map)
    monsterLayer.current = L.layerGroup().addTo(map)

    // 右键事件
    map.on('contextmenu', (e) => {
      if (onAdd) {
        onAdd({
          latlng: e.latlng,
          screenX: e.originalEvent.clientX,
          screenY: e.originalEvent.clientY
        })
      }
    })

    mapInstance.current = map

    return () => {
      map.remove()
      mapInstance.current = null
    }
  }, [])

  // 更新用户标记
  useEffect(() => {
    if (!markersLayer.current) return
    
    markersLayer.current.clearLayers()
    
    markers.forEach(m => {
      const marker = L.circleMarker([m.lat, m.lng], {
        radius: 10,
        fillColor: m.color,
        color: '#fff',
        weight: 2,
        fillOpacity: 0.9
      })
      
      if (m.tip) {
        marker.bindTooltip(m.tip, {
          className: 'dark-tooltip',
          direction: 'top',
          offset: [0, -10]
        })
      }
      
      marker.on('contextmenu', (e) => {
        L.DomEvent.stopPropagation(e)
        if (onDelete) onDelete(m.id)
      })
      
      marker.addTo(markersLayer.current)
    })
  }, [markers])

  // 更新传送点
  useEffect(() => {
    if (!waypointsLayer.current) return
    
    waypointsLayer.current.clearLayers()
    
    const iconColors = {
      'taxi': '#eab308',
      'phone-booth': '#06b6d4',
      'tower': '#f59e0b'
    }
    
    waypoints.forEach(w => {
      // 百分比坐标转换为实际坐标
      const lat = 8192 - (w.y / 100 * 8192)
      const lng = w.x / 100 * 8192
      
      const icon = L.divIcon({
        className: 'waypoint-icon',
        html: `<div style="
          width: 20px;
          height: 20px;
          background: ${iconColors[w.type] || '#888'};
          border: 2px solid #fff;
          border-radius: 50%;
          box-shadow: 0 2px 4px rgba(0,0,0,0.5);
        "></div>`,
        iconSize: [20, 20],
        iconAnchor: [10, 10]
      })
      
      const marker = L.marker([lat, lng], { icon })
      
      marker.bindTooltip(w.name, {
        className: 'dark-tooltip',
        direction: 'top',
        offset: [0, -12]
      })
      
      marker.addTo(waypointsLayer.current)
    })
  }, [waypoints])

  // 更新怪物标记
  useEffect(() => {
    if (!monsterLayer.current || !mapInstance.current) return
    
    monsterLayer.current.clearLayers()
    
    // 收集所有标记点的边界
    const markerBounds = []
    
    monsterMarkers.forEach(m => {
      // 百分比坐标转换为实际坐标 (x -> lng, y -> lat)
      // 地图尺寸为 7200x7200
      const lng = m.lng / 100 * 7200
      const lat = m.lat / 100 * 7200
      
      markerBounds.push([lat, lng])
      
      const icon = L.divIcon({
        className: 'monster-icon',
        html: `<div style="
          width: 18px;
          height: 18px;
          background: ${m.color};
          border: 2px solid #fff;
          border-radius: 50%;
          box-shadow: 0 2px 4px rgba(0,0,0,0.5);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 10px;
          color: #fff;
          font-weight: bold;
        ">${m.count}</div>`,
        iconSize: [18, 18],
        iconAnchor: [9, 9]
      })
      
      const marker = L.marker([lat, lng], { icon })
      
      marker.bindTooltip(m.tip, {
        className: 'dark-tooltip',
        direction: 'top',
        offset: [0, -12]
      })
      
      marker.addTo(monsterLayer.current)
    })
    
    // 如果有标记点，自动调整视图以显示所有标记
    if (markerBounds.length > 0) {
      const bounds = L.latLngBounds(markerBounds)
      mapInstance.current.fitBounds(bounds, { padding: [50, 50] })
    }
  }, [monsterMarkers])

  // 飞到指定位置
  useEffect(() => {
    if (!mapInstance.current || !flyTo) return
    
    if (flyTo.zoom !== undefined) {
      // 如果指定了 zoom，直接设置视图
      mapInstance.current.setView([flyTo.lat, flyTo.lng], flyTo.zoom, {
        animate: true,
        duration: 0.5
      })
    } else {
      // 否则使用原来的逻辑
      mapInstance.current.setView([flyTo.lat, flyTo.lng], 1, {
        animate: true,
        duration: 0.5
      })
    }
  }, [flyTo])

  return (
    <div ref={mapRef} style={{ width: '100%', height: '100%' }} />
  )
}
