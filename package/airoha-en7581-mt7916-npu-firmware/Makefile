include $(TOPDIR)/rules.mk

PKG_NAME:=airoha-en7581-mt7916-npu-firmware
PKG_VERSION:=clanker
PKG_RELEASE:=1

PKG_MAINTAINER:=ClankerNPU

include $(INCLUDE_DIR)/package.mk

define Package/airoha-en7581-mt7916-npu-firmware
  SECTION:=firmware
  CATEGORY:=Firmware
  TITLE:=Airoha AN7581 NPU firmware (MT7916 kite, ClankerNPU)
  DEPENDS:=@TARGET_airoha
  URL:=https://github.com/ClankerConstruction/ClankerNPU
  CONFLICTS:=airoha-en7581-npu-firmware airoha-en7581-mt7996-npu-firmware
endef

define Package/airoha-en7581-mt7916-npu-firmware/description
  Open-source Airoha AN7581 NPU firmware built from ClankerNPU for the
  MT7916 (kite) WiFi datapath. Installs the two firmware blobs requested
  by the airoha_npu host driver.
endef

define Build/Prepare
	[ -f ./src/en7581_npu_rv32.bin ] || { echo "ClankerNPU firmware binaries missing (src/)"; false; }
	$(INSTALL_DIR) $(PKG_BUILD_DIR)
	$(CP) ./src/. $(PKG_BUILD_DIR)/
endef

define Build/Compile
endef

define Package/airoha-en7581-mt7916-npu-firmware/install
	$(INSTALL_DIR) $(1)/lib/firmware/airoha
	$(CP) $(PKG_BUILD_DIR)/en7581_npu_rv32.bin \
	      $(PKG_BUILD_DIR)/en7581_npu_data.bin \
	      $(1)/lib/firmware/airoha
endef

$(eval $(call BuildPackage,airoha-en7581-mt7916-npu-firmware))
